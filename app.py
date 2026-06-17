from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from translator import TextToSQLTranslator


ROOT = Path(__file__).parent
SCHEMA_DIR = ROOT / "schemas"
SCHEMA_FILES = {
    "shop_db": SCHEMA_DIR / "shop_db.json",
    "university_db": SCHEMA_DIR / "university_db.json",
    "library_db": SCHEMA_DIR / "library_db.json",
}

QUERY_LIBRARY = {
    "Basic Select": [
        "show all customers",
        "show all orders",
        "show all products",
        "show customer names",
    ],
    "Filtering": [
        "show customers from Delhi",
        "show orders where status is shipped",
        "show products where category is electronics",
        "show orders where amount greater than 500",
    ],
    "Sorting And Limits": [
        "top 5 products by price",
        "highest price products",
        "lowest stock products",
        "show orders sorted by amount descending",
    ],
    "Aggregates": [
        "count orders",
        "total amount of orders",
        "average amount of orders",
        "maximum price of products",
    ],
    "Group By": [
        "average amount of orders by customer id",
        "count orders by status",
        "sum amount of orders by customer id",
        "count products by category",
    ],
    "Joins": [
        "show customer names with order amounts",
        "show orders with customer names",
        "show products with order quantities",
        "show customer names with product names",
    ],
}


def load_schema(schema_name: str) -> dict:
    with SCHEMA_FILES[schema_name].open("r", encoding="utf-8") as file:
        return json.load(file)


def load_all_schemas() -> dict[str, dict]:
    return {name: load_schema(name) for name in SCHEMA_FILES}


def set_prompt(prompt: str) -> None:
    st.session_state["prompt_input"] = prompt
    st.session_state["submitted_prompt"] = prompt


def get_translator(schema_name: str) -> TextToSQLTranslator:
    return TextToSQLTranslator(SCHEMA_FILES[schema_name])


def render_sidebar(schema: dict, all_schemas: dict[str, dict]) -> None:
    st.sidebar.markdown("## Project Guide")
    st.sidebar.selectbox(
        "Choose database",
        list(SCHEMA_FILES.keys()),
        key="selected_schema",
        help="Pick one sample database. Joins work between tables inside the selected database.",
    )
    st.sidebar.info(
        f"Database name: `{schema['database_name']}`\n\n"
        "This is the name of the sample database schema the app understands."
    )
    st.sidebar.caption(schema.get("description", ""))

    st.sidebar.markdown("### Other Database Names")
    st.sidebar.markdown("- `shop_db`")
    st.sidebar.markdown("- `university_db`")
    st.sidebar.markdown("- `library_db`")

    with st.sidebar.expander("All Database Tables", expanded=False):
        for database_name, schema_info in all_schemas.items():
            table_names = ", ".join(schema_info["tables"].keys())
            st.markdown(f"**{database_name}**")
            st.markdown(f"- {table_names}")

    with st.sidebar.expander("Tables", expanded=True):
        for table_name, config in schema["tables"].items():
            st.markdown(f"**{table_name}**")
            st.caption("Aliases: " + ", ".join(config.get("aliases", [])))
            for column_name, aliases in config["columns"].items():
                st.markdown(f"- `{column_name}`: {', '.join(aliases)}")

    with st.sidebar.expander("Relationships", expanded=False):
        for relation in schema.get("relationships", []):
            st.markdown(
                f"- `{relation['from_table']}.{relation['from_column']}` -> "
                f"`{relation['to_table']}.{relation['to_column']}`"
            )


def render_hero(schema: dict) -> None:
    st.markdown(
        f"""
        <style>
        :root {{
            --bg-cream: #fffaf4;
            --bg-soft: #fff4e6;
            --bg-panel: rgba(255, 255, 255, 0.88);
            --bg-panel-strong: rgba(255, 250, 243, 0.96);
            --ink: #1f2937;
            --muted: #6b7280;
            --accent: #ea580c;
            --accent-deep: #c2410c;
            --accent-soft: #ffedd5;
            --line: rgba(194, 65, 12, 0.18);
            --shadow: 0 22px 50px rgba(180, 83, 9, 0.12);
        }}
        .stApp {{
            background:
                radial-gradient(circle at 10% 0%, rgba(251, 146, 60, 0.20), transparent 22%),
                radial-gradient(circle at 100% 10%, rgba(253, 186, 116, 0.24), transparent 22%),
                linear-gradient(135deg, #fffaf4 0%, #fff3e2 48%, #fff9f1 100%);
            color: var(--ink);
        }}
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #fffaf4 0%, #fff5ea 100%) !important;
            border-right: 1px solid var(--line);
        }}
        [data-testid="stSidebar"] * {{
            color: var(--ink) !important;
        }}
        [data-testid="stSidebar"] .stAlert {{
            background: linear-gradient(135deg, #fff7ed, #ffedd5) !important;
            border: 1px solid #fdba74 !important;
            color: var(--accent-deep) !important;
            border-radius: 18px !important;
        }}
        [data-testid="stSidebar"] .stCaption {{
            color: var(--muted) !important;
        }}
        [data-testid="stSidebar"] details {{
            background: rgba(255, 255, 255, 0.9) !important;
            border: 1px solid rgba(194, 65, 12, 0.12) !important;
            border-radius: 16px !important;
            box-shadow: 0 10px 24px rgba(180, 83, 9, 0.06) !important;
        }}
        [data-testid="stSidebar"] summary {{
            background: linear-gradient(135deg, #fffaf4, #fff1df) !important;
            color: var(--ink) !important;
            border-radius: 16px !important;
            font-weight: 700 !important;
        }}
        [data-testid="stSidebar"] details div[role="button"] {{
            color: var(--ink) !important;
        }}
        .stApp, .stApp p, .stApp li, .stApp label, .stApp span, .stApp div {{
            color: var(--ink);
        }}
        .stMarkdown, .stText, .stCaption {{
            color: var(--ink) !important;
        }}
        .block-container {{
            max-width: 1220px;
            padding-top: 1.3rem;
            padding-bottom: 2.2rem;
        }}
        .stSelectbox [data-baseweb="select"] > div {{
            background: rgba(255, 255, 255, 0.92) !important;
            border: 1px solid var(--line) !important;
            border-radius: 16px !important;
            box-shadow: 0 10px 24px rgba(180, 83, 9, 0.06) !important;
        }}
        .stTabs [data-baseweb="tab"] {{
            color: var(--accent-deep) !important;
            font-weight: 700;
            background: rgba(255, 247, 237, 0.92) !important;
            border: 1px solid #fed7aa !important;
            border-radius: 999px;
            padding: 0.45rem 1rem !important;
            transition: all 120ms ease;
        }}
        .stTabs [aria-selected="true"] {{
            color: #ffffff !important;
            background: linear-gradient(135deg, #f97316, #ea580c) !important;
            border: 1px solid #ea580c !important;
            border-radius: 999px;
            box-shadow: 0 10px 22px rgba(234, 88, 12, 0.24);
        }}
        .stTabs [data-baseweb="tab"] p {{
            color: inherit !important;
        }}
        .stButton > button {{
            background: linear-gradient(135deg, #fff7ed, #ffedd5) !important;
            color: var(--ink) !important;
            border: 1px solid #fdba74 !important;
            border-radius: 16px !important;
            font-weight: 700 !important;
            box-shadow: 0 12px 24px rgba(180, 83, 9, 0.10) !important;
            min-height: 3rem !important;
        }}
        .stButton > button:hover {{
            background: linear-gradient(135deg, #fff1df, #ffe3c2) !important;
            color: var(--accent-deep) !important;
            transform: translateY(-1px);
            box-shadow: 0 16px 28px rgba(180, 83, 9, 0.14) !important;
            border-color: #fb923c !important;
        }}
        .stButton > button:focus {{
            outline: none !important;
            box-shadow: 0 0 0 4px rgba(249, 115, 22, 0.18) !important;
        }}
        .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, #f97316, #ea580c) !important;
            color: #ffffff !important;
            border: 2px solid #ea580c !important;
            box-shadow: 0 16px 30px rgba(234, 88, 12, 0.24) !important;
        }}
        .stButton > button[kind="primary"]:hover {{
            background: linear-gradient(135deg, #ea580c, #c2410c) !important;
            border-color: #c2410c !important;
            color: #ffffff !important;
        }}
        .stTextArea textarea {{
            background: #ffffff !important;
            color: var(--ink) !important;
            border: 1px solid rgba(148, 163, 184, 0.55) !important;
            border-radius: 18px !important;
            caret-color: var(--accent) !important;
            box-shadow: inset 0 1px 2px rgba(15, 23, 42, 0.04) !important;
        }}
        .stTextArea textarea::placeholder {{
            color: #94a3b8 !important;
        }}
        .stTextArea textarea:focus {{
            border: 1px solid #fb923c !important;
            box-shadow: 0 0 0 4px rgba(249, 115, 22, 0.14) !important;
        }}
        [data-testid="stCodeBlock"], .stCodeBlock {{
            background: linear-gradient(180deg, #fffdf9, #fff7ed) !important;
            border-radius: 18px !important;
            border: 1px solid #fed7aa !important;
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.6);
        }}
        [data-testid="stCodeBlock"] > div,
        [data-testid="stCodeBlock"] pre,
        [data-testid="stCodeBlock"] pre code,
        [data-testid="stCodeBlock"] .hljs,
        .stCodeBlock > div,
        .stCodeBlock pre,
        .stCodeBlock pre code,
        .stCodeBlock .hljs,
        .stCode pre,
        .stCode pre code,
        .stCode .hljs {{
            background: #fffaf2 !important;
            border-radius: 16px !important;
        }}
        [data-testid="stCodeBlock"] pre,
        [data-testid="stCodeBlock"] code,
        [data-testid="stCodeBlock"] span,
        .stCodeBlock pre,
        .stCodeBlock code,
        .stCodeBlock span,
        .stCode pre,
        .stCode code,
        pre {{
            color: var(--ink) !important;
        }}
        [data-testid="stCodeBlock"] .hljs-keyword,
        [data-testid="stCodeBlock"] .hljs-selector-tag,
        [data-testid="stCodeBlock"] .hljs-literal,
        [data-testid="stCodeBlock"] .hljs-title,
        [data-testid="stCodeBlock"] .hljs-name,
        [data-testid="stCodeBlock"] .hljs-built_in,
        [data-testid="stCodeBlock"] .hljs-string,
        [data-testid="stCodeBlock"] .hljs-number,
        [data-testid="stCodeBlock"] .hljs-attr,
        [data-testid="stCodeBlock"] .hljs-symbol,
        [data-testid="stCodeBlock"] .hljs-type,
        [data-testid="stCodeBlock"] .hljs-variable,
        [data-testid="stCodeBlock"] .hljs-template-variable,
        [data-testid="stCodeBlock"] .hljs-bullet,
        [data-testid="stCodeBlock"] .hljs-subst {{
            color: var(--ink) !important;
        }}
        code {{
            background: #fff7ed !important;
            color: var(--accent-deep) !important;
            border: 1px solid #fdba74 !important;
            border-radius: 10px !important;
            padding: 0.15rem 0.45rem !important;
        }}
        pre code {{
            background: transparent !important;
            color: inherit !important;
            border: 0 !important;
            padding: 0 !important;
        }}
        .hero-wrap {{
            position: relative;
            overflow: hidden;
            background:
                radial-gradient(circle at top right, rgba(251, 191, 36, 0.18), transparent 28%),
                linear-gradient(135deg, #fff8ef, #fff1df 55%, #ffe7d3);
            border: 1px solid rgba(251, 146, 60, 0.18);
            border-radius: 30px;
            padding: 2.2rem;
            box-shadow: var(--shadow);
            margin-bottom: 1.1rem;
        }}
        .hero-wrap:before {{
            content: "";
            position: absolute;
            inset: auto -120px -140px auto;
            width: 340px;
            height: 340px;
            background: radial-gradient(circle, rgba(251, 146, 60, 0.12), transparent 60%);
        }}
        .eyebrow {{
            display: inline-block;
            padding: 0.42rem 0.82rem;
            border-radius: 999px;
            background: #ffffff;
            color: var(--accent-deep);
            border: 1px solid #fed7aa;
            font-size: 0.78rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 1rem;
            box-shadow: 0 8px 18px rgba(180, 83, 9, 0.08);
        }}
        .hero-grid {{
            display: grid;
            grid-template-columns: 1.4fr 0.8fr;
            gap: 1rem;
            align-items: end;
        }}
        .hero-title {{
            margin: 0;
            color: #111827;
            font-size: clamp(2.5rem, 5vw, 4rem);
            line-height: 0.93;
            letter-spacing: -0.05em;
            max-width: 12ch;
        }}
        .hero-copy {{
            margin: 0.9rem 0 0;
            color: #4b5563;
            font-size: 1.03rem;
            max-width: 58ch;
        }}
        .stat-card {{
            background: rgba(255,255,255,0.82);
            border: 1px solid rgba(251, 146, 60, 0.18);
            border-radius: 22px;
            padding: 1rem 1.1rem;
            color: var(--ink);
            box-shadow: 0 14px 32px rgba(180, 83, 9, 0.08);
            backdrop-filter: blur(6px);
        }}
        .stat-label {{
            color: var(--accent-deep);
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }}
        .stat-value {{
            font-size: 1.35rem;
            margin-top: 0.35rem;
            font-weight: 700;
            color: #111827;
        }}
        .glass {{
            background: var(--bg-panel);
            border: 1px solid rgba(194, 65, 12, 0.12);
            border-radius: 24px;
            padding: 1.25rem;
            box-shadow: 0 18px 42px rgba(180, 83, 9, 0.08);
            backdrop-filter: blur(8px);
        }}
        .section-label {{
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--accent-deep);
            margin-bottom: 0.35rem;
            font-weight: 700;
        }}
        .mini-note {{
            color: var(--muted);
            font-size: 0.95rem;
        }}
        @media (max-width: 900px) {{
            .hero-grid {{
                grid-template-columns: 1fr;
            }}
            .hero-wrap {{
                padding: 1.4rem;
            }}
        }}
        </style>
        <div class="hero-wrap">
            <div class="eyebrow">Text to SQL Studio</div>
            <div class="hero-grid">
                <div>
                    <h1 class="hero-title">Ask in English. Get SQL back.</h1>
                    <p class="hero-copy">
                        This app understands the sample database <b>{schema['database_name']}</b>,
                        including filters, aggregates, grouping, sorting, limits, and schema-based joins.
                    </p>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Database Name</div>
                    <div class="stat-value">{schema['database_name']}</div>
                    <div class="stat-label" style="margin-top:0.9rem;">What It Means</div>
                    <div style="margin-top:0.35rem;color:#4b5563;">
                        It is the sample database identifier used by this project. You can rename it
                        or replace the schema later with your own real database.
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Text to SQL Studio",
        page_icon="T",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    if "selected_schema" not in st.session_state:
        st.session_state["selected_schema"] = "shop_db"

    all_schemas = load_all_schemas()
    schema = all_schemas[st.session_state["selected_schema"]]
    translator = get_translator(st.session_state["selected_schema"])
    render_sidebar(schema, all_schemas)
    render_hero(schema)

    tab_generate, tab_library, tab_schema = st.tabs(["SQL Generator", "Command Library", "Schema Guide"])

    with tab_generate:
        left_col, right_col = st.columns([1.15, 0.85], gap="large")

        with left_col:
            st.markdown('<div class="glass">', unsafe_allow_html=True)
            st.markdown('<div class="section-label">Write Your Request</div>', unsafe_allow_html=True)
            prompt = st.text_area(
                "Write Your Request",
                key="prompt_input",
                height=180,
                placeholder="Example: show customer names with order amounts",
                label_visibility="collapsed",
            )
            st.caption("Try plain-English requests for select, where, group by, aggregates, or joins.")
            if st.button("Generate SQL", type="primary", use_container_width=True):
                st.session_state["submitted_prompt"] = prompt

            st.markdown('<div class="section-label" style="margin-top:1rem;">Popular Prompts</div>', unsafe_allow_html=True)
            quick_cols = st.columns(2, gap="small")
            quick_prompts = [
                "show all customers",
                "count orders",
                "top 5 products by price",
                "show customer names with order amounts",
                "show products with order quantities",
                "sum amount of orders by customer id",
            ]
            for index, example in enumerate(quick_prompts):
                with quick_cols[index % 2]:
                    st.button(
                        example,
                        key=f"quick_{index}",
                        on_click=set_prompt,
                        args=(example,),
                        use_container_width=True,
                    )
            st.markdown("</div>", unsafe_allow_html=True)

        with right_col:
            st.markdown('<div class="glass">', unsafe_allow_html=True)
            st.markdown('<div class="section-label">Generated SQL</div>', unsafe_allow_html=True)
            active_prompt = st.session_state.get("submitted_prompt") or st.session_state.get("prompt_input", "")
            if active_prompt:
                try:
                    mentioned_databases = [name for name in SCHEMA_FILES if name in active_prompt.lower()]
                    if len(set(mentioned_databases)) > 1:
                        raise ValueError(
                            "You are trying to join database names. Select one database from the sidebar, "
                            "then join tables inside it, like customers and orders."
                        )
                    if mentioned_databases and mentioned_databases[0] != schema["database_name"]:
                        raise ValueError(
                            f"This prompt mentions `{mentioned_databases[0]}`, but the selected database is "
                            f"`{schema['database_name']}`. Switch the database from the sidebar first."
                        )
                    result = translator.translate(active_prompt)
                    st.code(result.sql, language="sql")
                    st.markdown('<div class="section-label" style="margin-top:1rem;">Translator Notes</div>', unsafe_allow_html=True)
                    for note in result.notes:
                        st.write(f"- {note}")
                except Exception as error:
                    st.error(str(error))
                    st.info(
                        "Use table names from one selected database only. "
                        "Examples: `customers with orders`, `students with courses`, `members with books`."
                    )
            else:
                st.info("Enter a request on the left and click `Generate SQL`.")
            st.markdown("</div>", unsafe_allow_html=True)

    with tab_library:
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Command Library</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="mini-note">These are example natural-language commands you can type. '
            'The join examples use relationships in the sample schema.</div>',
            unsafe_allow_html=True,
        )
        for category, prompts in QUERY_LIBRARY.items():
            st.markdown(f"### {category}")
            cols = st.columns(2, gap="small")
            for index, prompt in enumerate(prompts):
                with cols[index % 2]:
                    st.button(
                        prompt,
                        key=f"library_{category}_{index}",
                        on_click=set_prompt,
                        args=(prompt,),
                        use_container_width=True,
                    )
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_schema:
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Schema Guide</div>', unsafe_allow_html=True)
        st.write(f"Database name: `{schema['database_name']}`")
        st.write(schema.get("description", ""))
        st.write(
            "The database name is just the label for this sample schema. "
            "In a real project, this would be the actual database you connect to."
        )
        st.markdown("### Example Database Names")
        st.markdown("- `shop_db` for ecommerce data")
        st.markdown("- `university_db` for students, courses, and enrollments")
        st.markdown("- `library_db` for members, books, authors, and loans")
        st.markdown("### Tables In All Databases")
        for database_name, schema_info in all_schemas.items():
            st.markdown(f"**{database_name}**")
            for table_name in schema_info["tables"].keys():
                st.markdown(f"- `{table_name}`")

        st.markdown("### Tables")
        table_cols = st.columns(2, gap="large")
        for index, (table_name, config) in enumerate(schema["tables"].items()):
            with table_cols[index % 2]:
                st.markdown(f"**{table_name}**")
                st.caption("Aliases: " + ", ".join(config.get("aliases", [])))
                for column_name, aliases in config["columns"].items():
                    st.markdown(f"- `{column_name}`: {', '.join(aliases)}")

        st.markdown("### Relationships")
        for relation in schema.get("relationships", []):
            st.markdown(
                f"- `{relation['from_table']}.{relation['from_column']}` joins to "
                f"`{relation['to_table']}.{relation['to_column']}`"
            )
        st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
