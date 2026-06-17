from __future__ import annotations

import json
import re
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class TranslationResult:
    sql: str
    detected_table: str
    intent: str
    notes: list[str]


class TextToSQLTranslator:
    AGGREGATE_PATTERNS = {
        "count": ["count", "how many", "number of"],
        "sum": ["sum", "total"],
        "avg": ["average", "avg", "mean"],
        "max": ["highest", "maximum", "max", "largest"],
        "min": ["lowest", "minimum", "min", "smallest"],
    }

    JOIN_KEYWORDS = ["join", "with", "along with", "together with"]
    FILTER_VALUE_ALIASES = {
        "city": {
            "bangalore": "bengaluru",
        }
    }

    def __init__(self, schema_path: str | Path = "schema.json") -> None:
        self.schema_path = Path(schema_path)
        with self.schema_path.open("r", encoding="utf-8") as file:
            self.schema = json.load(file)
        self.tables = self.schema["tables"]
        self.relationships = self.schema.get("relationships", [])

    def translate(self, text: str) -> TranslationResult:
        cleaned = self._normalize(text)
        detected_tables = self._detect_tables(cleaned)
        if not detected_tables:
            raise ValueError("Could not detect a table from the request.")

        use_join = len(detected_tables) > 1 or any(keyword in cleaned for keyword in self.JOIN_KEYWORDS)
        if use_join:
            return self._translate_join_query(cleaned, detected_tables)
        return self._translate_single_table_query(cleaned, detected_tables[0])

    def _translate_single_table_query(self, text: str, table: str) -> TranslationResult:
        selected_column = self._detect_column(text, table)
        aggregate = self._detect_aggregate(text)
        group_by = self._detect_group_by(text, [table], aggregate)
        order_by, order_direction = self._detect_order(text, [table], selected_column)
        limit = self._detect_limit(text)
        filters = self._detect_filters(text, [table])
        aggregate_column = self._detect_metric_column(text, table) if aggregate else None

        notes: list[str] = [f"Detected table: {table}"]
        select_sql = "*"
        intent = "select"

        if aggregate:
            intent = aggregate
            aggregate_column = aggregate_column or selected_column or self._default_aggregate_column(table)
            if aggregate == "count":
                target = "*" if "all" in text or not selected_column else selected_column
                select_sql = f"COUNT({target}) AS count_value"
            else:
                select_sql = f"{aggregate.upper()}({aggregate_column}) AS {aggregate}_value"
            notes.append(f"Detected aggregate: {aggregate}")
            notes.append(f"Detected value column: {aggregate_column}")
        elif selected_column and not order_by and not filters:
            select_sql = selected_column
            notes.append(f"Detected column: {selected_column}")

        if group_by:
            if aggregate:
                select_sql = f"{group_by}, {select_sql}"
            else:
                select_sql = group_by
            notes.append(f"Detected group by column: {group_by}")

        query_parts = [f"SELECT {select_sql}", f"FROM {table}"]

        if filters:
            query_parts.append(f"WHERE {' AND '.join(filters)}")
            notes.append(f"Detected filters: {', '.join(filters)}")

        if group_by:
            query_parts.append(f"GROUP BY {group_by}")

        if order_by:
            query_parts.append(f"ORDER BY {order_by} {order_direction}")
            notes.append(f"Detected sort: {order_by} {order_direction}")

        if limit:
            query_parts.append(f"LIMIT {limit}")
            notes.append(f"Detected limit: {limit}")

        sql = "\n".join(query_parts) + ";"
        return TranslationResult(sql=sql, detected_table=table, intent=intent, notes=notes)

    def _translate_join_query(self, text: str, tables: list[str]) -> TranslationResult:
        join_tables = self._expand_tables_for_join(tables)
        join_clauses = self._build_join_clauses(join_tables)
        aggregate = self._detect_aggregate(text)
        filters = self._detect_filters(text, join_tables)
        group_by = self._detect_group_by(text, join_tables, aggregate)
        order_by, order_direction = self._detect_order(text, join_tables, None)
        limit = self._detect_limit(text)

        selected_columns = self._detect_join_columns(text, join_tables)
        aggregate_column = self._detect_join_metric_column(text, join_tables) if aggregate else None

        notes = [f"Detected tables: {', '.join(join_tables)}", "Using joins based on schema relationships"]
        intent = "join"

        if aggregate:
            intent = aggregate
            aggregate_column = aggregate_column or self._default_join_metric_column(join_tables)
            if aggregate == "count":
                aggregate_sql = f"COUNT({aggregate_column or '*'}) AS count_value"
            else:
                aggregate_sql = f"{aggregate.upper()}({aggregate_column}) AS {aggregate}_value"

            if group_by:
                select_parts = [group_by, aggregate_sql]
                notes.append(f"Detected group by column: {group_by}")
            else:
                select_parts = [aggregate_sql]
            notes.append(f"Detected aggregate: {aggregate}")
            if aggregate_column:
                notes.append(f"Detected value column: {aggregate_column}")
        else:
            select_parts = selected_columns or self._default_join_columns(join_tables)
            notes.append(f"Detected columns: {', '.join(select_parts)}")

        query_parts = [f"SELECT {', '.join(select_parts)}", f"FROM {join_clauses[0]}"]
        query_parts.extend(join_clauses[1:])

        if filters:
            query_parts.append(f"WHERE {' AND '.join(filters)}")
            notes.append(f"Detected filters: {', '.join(filters)}")

        if aggregate and group_by:
            query_parts.append(f"GROUP BY {group_by}")

        if order_by:
            query_parts.append(f"ORDER BY {order_by} {order_direction}")
            notes.append(f"Detected sort: {order_by} {order_direction}")

        if limit:
            query_parts.append(f"LIMIT {limit}")
            notes.append(f"Detected limit: {limit}")

        sql = "\n".join(query_parts) + ";"
        return TranslationResult(sql=sql, detected_table=", ".join(join_tables), intent=intent, notes=notes)

    def _normalize(self, text: str) -> str:
        lowered = text.lower().strip()
        lowered = re.sub(r"\s+", " ", lowered)
        return lowered

    def _detect_tables(self, text: str) -> list[str]:
        matches: list[tuple[int, int, str]] = []
        matched_tables: set[str] = set()
        for table_name, config in self.tables.items():
            aliases = [table_name, *config.get("aliases", [])]
            best_score = -1
            best_position = 10**9
            for alias in aliases:
                match = re.search(rf"\b{re.escape(alias)}\b", text)
                if match:
                    score = len(alias) + (20 if alias == table_name else 0)
                    if score > best_score:
                        best_score = score
                        best_position = match.start()
            if best_score >= 0:
                matches.append((best_position, -best_score, table_name))
                matched_tables.add(table_name)

        for position, score, table_name in self._detect_tables_from_columns(text):
            if table_name not in matched_tables:
                matches.append((position, score, table_name))

        matches.sort()
        return [table_name for _, _, table_name in matches]

    def _detect_tables_from_columns(self, text: str) -> list[tuple[int, int, str]]:
        raw_matches: list[tuple[int, int, str]] = []
        for table_name, config in self.tables.items():
            best_score = -1
            best_position = 10**9
            for column_name, aliases in config["columns"].items():
                candidates = [column_name, *aliases]
                for alias in candidates:
                    match = re.search(rf"\b{re.escape(alias)}\b", text)
                    if match:
                        score = len(alias) + (20 if alias == column_name else 0)
                        if score > best_score:
                            best_score = score
                            best_position = match.start()
            if best_score >= 0:
                raw_matches.append((best_position, best_score, table_name))

        if not raw_matches:
            return []

        strongest_score = max(score for _, score, _ in raw_matches)
        matches = [
            (position, -score, table_name)
            for position, score, table_name in raw_matches
            if score >= strongest_score - 8
        ]
        return matches

    def _detect_column(self, text: str, table: str) -> str | None:
        columns = self.tables[table]["columns"]
        best_match: tuple[int, str] | None = None
        for column_name, aliases in columns.items():
            candidates = [column_name, *aliases]
            for alias in candidates:
                if re.search(rf"\b{re.escape(alias)}\b", text):
                    score = len(alias)
                    if not best_match or score > best_match[0]:
                        best_match = (score, column_name)
        return best_match[1] if best_match else None

    def _detect_aggregate(self, text: str) -> str | None:
        for aggregate, patterns in self.AGGREGATE_PATTERNS.items():
            if any(pattern in text for pattern in patterns):
                return aggregate
        return None

    def _detect_metric_column(self, text: str, table: str) -> str | None:
        columns = self.tables[table]["columns"]
        metric_patterns = [
            r"(?:sum|total|average|avg|mean|max|maximum|min|minimum|highest|lowest|largest|smallest)\s+([a-z_ ]+?)(?:\s+of\s+|\s+by\s+|$)",
            r"(?:how many|number of)\s+([a-z_ ]+?)(?:\s+by\s+|$)",
        ]
        for pattern in metric_patterns:
            match = re.search(pattern, text)
            if not match:
                continue
            phrase = match.group(1).strip()
            best_match: tuple[int, str] | None = None
            for column_name, aliases in columns.items():
                candidates = [column_name, *aliases]
                for alias in candidates:
                    if alias in phrase:
                        score = len(alias) + (20 if alias == column_name else 0)
                        if not best_match or score > best_match[0]:
                            best_match = (score, column_name)
            if best_match:
                return best_match[1]
        return None

    def _detect_join_metric_column(self, text: str, tables: list[str]) -> str | None:
        for table in tables:
            column = self._detect_metric_column(text, table)
            if column:
                return f"{table}.{column}"
        return None

    def _detect_group_by(self, text: str, tables: list[str], aggregate: str | None) -> str | None:
        if not aggregate and "group by" not in text:
            return None

        match = re.search(r"(?:group by|per|by)\s+([a-z_ ]+)", text)
        if not match:
            return None
        phrase = match.group(1).strip()
        best_match: tuple[int, str] | None = None
        for table in tables:
            for column_name, aliases in self.tables[table]["columns"].items():
                candidates = [column_name, *aliases]
                for alias in candidates:
                    if alias in phrase:
                        score = len(alias)
                        qualified = f"{table}.{column_name}" if len(tables) > 1 else column_name
                        if not best_match or score > best_match[0]:
                            best_match = (score, qualified)
        return best_match[1] if best_match else None

    def _detect_order(self, text: str, tables: list[str], selected_column: str | None) -> tuple[str | None, str]:
        direction = "DESC" if any(word in text for word in ["top", "highest", "largest"]) else "ASC"
        if any(word in text for word in ["descending", "desc"]):
            direction = "DESC"
        if any(word in text for word in ["ascending", "asc", "lowest", "smallest"]):
            direction = "ASC"

        if not any(word in text for word in ["top", "order by", "sorted by", "highest", "lowest", "largest", "smallest"]):
            return None, direction

        best_match: tuple[int, str] | None = None
        for table in tables:
            for column_name, aliases in self.tables[table]["columns"].items():
                candidates = [column_name, *aliases]
                for alias in candidates:
                    if alias in text:
                        score = len(alias)
                        qualified = f"{table}.{column_name}" if len(tables) > 1 else column_name
                        if not best_match or score > best_match[0]:
                            best_match = (score, qualified)

        if best_match:
            return best_match[1], direction
        return selected_column, direction

    def _detect_limit(self, text: str) -> int | None:
        match = re.search(r"\btop\s+(\d+)\b", text) or re.search(r"\blimit\s+(\d+)\b", text)
        if match:
            return int(match.group(1))
        return None

    def _detect_filters(self, text: str, tables: list[str]) -> list[str]:
        filters: list[str] = []

        explicit_match = re.search(r"where\s+(.+)", text)
        if explicit_match:
            where_part = explicit_match.group(1)
            filters.extend(self._parse_filter_segment(where_part, tables))

        for table in tables:
            for column_name, aliases in self.tables[table]["columns"].items():
                candidates = [column_name, *aliases]
                for alias in candidates:
                    pattern = rf"{re.escape(alias)}\s+(?:is|=|equals)\s+([a-z0-9@._-]+)"
                    match = re.search(pattern, text)
                    if match:
                        filters.append(self._format_filter(table, column_name, match.group(1), len(tables) > 1))
                        break

                if column_name == "city":
                    loose_match = re.search(r"\bfrom\s+([a-z0-9_-]+)", text)
                    if loose_match and not any("city " in existing for existing in filters):
                        filters.append(self._format_filter(table, "city", loose_match.group(1), len(tables) > 1))
                    city_match = re.search(r"\bcity\s+([a-z0-9_-]+)", text)
                    if city_match and not any("city " in existing for existing in filters):
                        filters.append(self._format_filter(table, "city", city_match.group(1), len(tables) > 1))

                if column_name in {"country", "category", "status"}:
                    loose_match = re.search(r"\bin\s+([a-z0-9_-]+)", text)
                    if (
                        loose_match
                        and loose_match.group(1) not in self._all_column_aliases()
                        and not any(f"{column_name} " in existing for existing in filters)
                    ):
                        filters.append(self._format_filter(table, column_name, loose_match.group(1), len(tables) > 1))

        return self._deduplicate(filters)

    def _parse_filter_segment(self, segment: str, tables: list[str]) -> list[str]:
        filters: list[str] = []
        parts = re.split(r"\s+and\s+", segment)
        for part in parts:
            part = part.strip()
            matched = False
            for table in tables:
                for column_name, aliases in self.tables[table]["columns"].items():
                    candidates = [column_name, *aliases]
                    for alias in candidates:
                        pattern = rf"{re.escape(alias)}\s*(?:is|=|equals|greater than|less than|after|before)\s*([a-z0-9@._-]+)"
                        match = re.search(pattern, part)
                        if match:
                            operator = self._detect_operator(part)
                            filters.append(
                                self._format_filter(table, column_name, match.group(1), len(tables) > 1, operator)
                            )
                            matched = True
                            break
                    if matched:
                        break
                if matched:
                    break
        return filters

    def _detect_join_columns(self, text: str, tables: list[str]) -> list[str]:
        phrase_preferences = [
            ("customer name", "customers.name"),
            ("customer names", "customers.name"),
            ("order amount", "orders.amount"),
            ("order amounts", "orders.amount"),
            ("order id", "orders.id"),
            ("order ids", "orders.id"),
            ("product name", "products.name"),
            ("product names", "products.name"),
            ("order quantity", "order_items.quantity"),
            ("order quantities", "order_items.quantity"),
            ("quantity", "order_items.quantity"),
            ("unit price", "order_items.unit_price"),
        ]
        preferred = [column for phrase, column in phrase_preferences if phrase in text and column.split(".")[0] in tables]
        if "product" in text and any(phrase in text for phrase in ["quantity", "order quantity", "order quantities"]):
            preferred.insert(0, "products.name")
        if preferred:
            return self._deduplicate(preferred)

        selected: list[str] = []
        for table in tables:
            for column_name, aliases in self.tables[table]["columns"].items():
                candidates = [column_name, *aliases]
                if any(re.search(rf"\b{re.escape(alias)}\b", text) for alias in candidates):
                    qualified = f"{table}.{column_name}"
                    if qualified not in selected:
                        selected.append(qualified)

        if selected:
            return selected

        if "customer" in text and "order" in text:
            return ["customers.name", "orders.id", "orders.amount", "orders.status"]
        if "product" in text and "order" in text:
            return ["products.name", "orders.id", "order_items.quantity", "order_items.unit_price"]
        return self._default_join_columns(tables)

    def _default_join_columns(self, tables: list[str]) -> list[str]:
        defaults: list[str] = []
        preferred = {
            "customers": ["name", "city"],
            "orders": ["id", "amount", "status"],
            "products": ["name", "price", "category"],
            "order_items": ["quantity", "unit_price"],
        }
        for table in tables:
            for column in preferred.get(table, ["id"]):
                if column in self.tables[table]["columns"]:
                    defaults.append(f"{table}.{column}")
                    if len(defaults) >= 4:
                        return defaults
        return defaults or [f"{tables[0]}.id"]

    def _expand_tables_for_join(self, tables: list[str]) -> list[str]:
        if len(tables) <= 1:
            return tables

        result: list[str] = [tables[0]]
        for target in tables[1:]:
            path = self._find_table_path(result[-1], target)
            if not path:
                if target not in result:
                    result.append(target)
                continue
            for table in path[1:]:
                if table not in result:
                    result.append(table)
        return result

    def _find_table_path(self, start: str, target: str) -> list[str] | None:
        if start == target:
            return [start]

        graph: dict[str, list[str]] = {}
        for relation in self.relationships:
            graph.setdefault(relation["from_table"], []).append(relation["to_table"])
            graph.setdefault(relation["to_table"], []).append(relation["from_table"])

        queue: deque[list[str]] = deque([[start]])
        visited = {start}
        while queue:
            path = queue.popleft()
            node = path[-1]
            for neighbor in graph.get(node, []):
                if neighbor in visited:
                    continue
                next_path = path + [neighbor]
                if neighbor == target:
                    return next_path
                visited.add(neighbor)
                queue.append(next_path)
        return None

    def _build_join_clauses(self, tables: list[str]) -> list[str]:
        clauses = [tables[0]]
        included = {tables[0]}

        while len(included) < len(tables):
            progress = False
            for relation in self.relationships:
                from_table = relation["from_table"]
                to_table = relation["to_table"]
                if from_table in included and to_table in tables and to_table not in included:
                    clauses.append(
                        f"JOIN {to_table} ON {from_table}.{relation['from_column']} = {to_table}.{relation['to_column']}"
                    )
                    included.add(to_table)
                    progress = True
                elif to_table in included and from_table in tables and from_table not in included:
                    clauses.append(
                        f"JOIN {from_table} ON {from_table}.{relation['from_column']} = {to_table}.{relation['to_column']}"
                    )
                    included.add(from_table)
                    progress = True
            if not progress:
                raise ValueError("Could not build a join path for the detected tables.")

        return clauses

    def _detect_operator(self, text: str) -> str:
        if "greater than" in text:
            return ">"
        if "less than" in text:
            return "<"
        if "after" in text:
            return ">"
        if "before" in text:
            return "<"
        return "="

    def _format_filter(
        self,
        table: str,
        column_name: str,
        value: str,
        qualify: bool,
        operator: str = "=",
    ) -> str:
        left = f"{table}.{column_name}" if qualify else column_name
        value = self._canonicalize_filter_value(column_name, value)
        if re.fullmatch(r"\d+(?:\.\d+)?", value):
            return f"{left} {operator} {value}"
        return f"{left} {operator} '{value}'"

    def _canonicalize_filter_value(self, column_name: str, value: str) -> str:
        return self.FILTER_VALUE_ALIASES.get(column_name, {}).get(value, value)

    def _all_column_aliases(self) -> set[str]:
        aliases: set[str] = set()
        for config in self.tables.values():
            for column_name, column_aliases in config["columns"].items():
                aliases.add(column_name)
                aliases.update(column_aliases)
        return aliases

    def _deduplicate(self, items: list[str]) -> list[str]:
        seen: set[str] = set()
        unique: list[str] = []
        for item in items:
            if item not in seen:
                seen.add(item)
                unique.append(item)
        return unique

    def _default_aggregate_column(self, table: str) -> str:
        numeric_preference = {
            "orders": ["amount", "id"],
            "products": ["price", "stock", "id"],
            "customers": ["id"],
            "order_items": ["quantity", "unit_price", "id"],
        }
        for column in numeric_preference.get(table, ["id"]):
            if column in self.tables[table]["columns"]:
                return column
        return "id"

    def _default_join_metric_column(self, tables: list[str]) -> str:
        for table in tables:
            candidate = self._default_aggregate_column(table)
            if candidate:
                return f"{table}.{candidate}"
        return f"{tables[0]}.id"


def translate_text(text: str) -> dict[str, Any]:
    translator = TextToSQLTranslator()
    result = translator.translate(text)
    return {
        "sql": result.sql,
        "table": result.detected_table,
        "intent": result.intent,
        "notes": result.notes,
    }
