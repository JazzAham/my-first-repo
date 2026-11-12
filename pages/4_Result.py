def show_prediction():
    center_header("Heart Disease Prediction")

    if not st.session_state.reg:
        st.info("Please complete Registration first.")
        st.button("Go to Registration", on_click=lambda: goto("registration"))
        return

    try:
        model, feat_order = load_dataset_and_train()
    except Exception as e:
        st.error(f"Model training failed: {e}")
        st.button("⬅ Back to Home", on_click=lambda: goto("home"))
        return

    user_vals = {
        "age": st.session_state.reg.get("age", 30),
        "sex": st.session_state.reg.get("sex", 0),
        **st.session_state.checkup
    }

    st.subheader("Enter/confirm features for the ML model:")
    dynamic_inputs = {}
    with st.form("prediction_features_form"):
        for f in feat_order:
            v = user_vals.get(f, 0)
            if isinstance(v, float):
                dynamic_inputs[f] = st.number_input(f"{f}", value=float(v))
            else:
                dynamic_inputs[f] = st.number_input(f"{f}", value=int(v))

        c1, c2 = st.columns([1,1])
        predict_only = c1.form_submit_button("Predict")
        predict_next = c2.form_submit_button("Predict & Next ➡️")

        if predict_only or predict_next:
            pred, proba = predict_from_user_inputs(model, feat_order, dynamic_inputs)
            st.session_state.prediction = {
                "pred": int(pred),
                "probability": float(proba),
                "feature_order": feat_order,
                "features": dynamic_inputs
            }
            st.success(f"Saved: Pred={pred} (1=disease)  |  Prob={proba:.2f}")
            if predict_next:
                goto("disease_flag")
                st.experimental_rerun()

    st.write("")
    st.button("⬅ Back to Home", on_click=lambda: goto("home"))