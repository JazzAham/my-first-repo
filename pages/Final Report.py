def show_disease_flag():
    center_header("Disease? (Yes/No)")
    st.write("Set a manual label if a doctor confirms the final diagnosis.")

    c1, c2, c3 = st.columns([1,1,1])
    with c1:
        if st.button("YES (Has disease)"):
            st.session_state.disease_flag = 1
            st.success("Set to YES.")
    with c2:
        if st.button("NO (No disease)"):
            st.session_state.disease_flag = 0
            st.success("Set to NO.")
    with c3:
        if st.button("Save & Next ➡️"):
            if st.session_state.disease_flag is None:
                st.warning("Please choose YES or NO first.")
            else:
                goto("final_report")
                st.experimental_rerun()

    st.write("")
    st.button("⬅ Back to Home", on_click=lambda: goto("home"))
