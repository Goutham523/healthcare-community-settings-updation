import streamlit as st
import psycopg2
import json


def get_db():
    return psycopg2.connect(
        host=st.secrets["HEALTHCARE_DB_HOST"],
        port=st.secrets["HEALTHCARE_DB_PORT"],
        user=st.secrets["HEALTHCARE_DB_USER"],
        password=st.secrets["HEALTHCARE_DB_PASS"],
        dbname=st.secrets["HEALTHCARE_DB_BASE"],
    )


def fetch_communities():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, title, category, description, settings
            FROM community_pages
            ORDER BY created_at DESC
            """
        )
        rows = cur.fetchall()
    conn.close()

    return [
        {
            "id": r[0],
            "title": r[1],
            "category": r[2],
            "description": r[3],
            "settings": r[4] or {},
        }
        for r in rows
    ]


def save_community_settings(community_id: int, settings: dict):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE community_pages
            SET settings = %s
            WHERE id = %s
            """,
            (json.dumps(settings), community_id),
        )
        conn.commit()
    conn.close()


st.title("⺌ Community AI Settings")

communities = fetch_communities()

for c in communities:
    with st.expander(f"{c['title']}  ({c['category']})"):
        st.caption(c["description"] or "No description")

        settings = c["settings"]

        st.markdown("### ⚙️ AI Behavior Settings")

        emotional_baseline = st.text_input(
            "Emotional baseline",
            value=settings.get("emotional_baseline", ""),
            key=f"emotion_{c['id']}",
        )

        post_energy = st.selectbox(
            "Post energy",
            ["none", "very_low", "low", "medium", "high"],
            index=["none", "very_low", "low", "medium", "high"].index(
                settings.get("post_energy", "medium")
            ),
            key=f"energy_{c['id']}",
        )

        allowed_intents = st.multiselect(
            "Allowed intents",
            ["story", "rant", "ask advice", "get clarity", "update", "alert"],
            default=settings.get("allowed_intents", []),
            key=f"intents_{c['id']}",
        )

        language_style = st.text_input(
            "Language style",
            value=settings.get("language_style", ""),
            key=f"lang_{c['id']}",
        )

        distortion_level = st.selectbox(
            "Distortion level",
            ["none", "very_light", "light", "medium", "heavy"],
            index=["none", "very_light", "light", "medium", "heavy"].index(
                settings.get("distortion_level", "light")
            ),
            key=f"dist_{c['id']}",
        )

        if st.button("💾 Save settings", key=f"save_{c['id']}"):
            payload = {
                "emotional_baseline": emotional_baseline,
                "post_energy": post_energy,
                "allowed_intents": allowed_intents,
                "language_style": language_style,
                "distortion_level": distortion_level,
            }

            save_community_settings(c["id"], payload)
            st.session_state["settings_saved"] = True
            st.success("✅ Settings saved successfully")
            st.rerun()

        if st.session_state.get("settings_saved"):
            st.success("✅ Settings saved successfully")
            del st.session_state["settings_saved"]
