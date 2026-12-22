
import streamlit as st
import requests
import pandas as pd
from snowflake.snowpark.functions import col

# Display title and description
st.title("🥤 Customize Your Smoothie! 🥤")
st.write("Choose the fruits you want in your custom Smoothie!")

# Get customer name
name_on_order = st.text_input("Name on Smoothie:")
st.write("The name on your Smoothie will be:", name_on_order)

# Connect to Snowflake
cnx = st.connection("snowflake")
session = cnx.session()

# Get fruit options including SEARCH_ON
my_dataframe = (
    session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS")
    .select(col("FRUIT_NAME"), col("SEARCH_ON"))
)

# Convert Snowpark DataFrame to Pandas DataFrame
pd_df = my_dataframe.to_pandas()

# Display fruit mapping for checking
st.dataframe(pd_df, use_container_width=True)

# Select ingredients
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    pd_df["FRUIT_NAME"].tolist(),
    max_selections=5
)

# Process selected fruits
if ingredients_list:

    ingredients_string = ""

    for fruit_chosen in ingredients_list:

        ingredients_string += fruit_chosen + " "

        # Find the corresponding SEARCH_ON value
        search_on = pd_df.loc[
            pd_df["FRUIT_NAME"] == fruit_chosen,
            "SEARCH_ON"
        ].iloc[0]

        st.write(
            "The search value for ",
            fruit_chosen,
            " is ",
            search_on,
            "."
        )

        # Display nutrition heading
        st.subheader(fruit_chosen + " Nutrition Information")

        try:
            # Call SmoothieFroot API using SEARCH_ON
            smoothiefroot_response = requests.get(
                "https://my.smoothiefroot.com/api/fruit/"
                + str(search_on).lower().replace(" ", ""),
                timeout=15
            )

            smoothiefroot_response.raise_for_status()

            # Display nutrition information
            sf_df = st.dataframe(
                data=smoothiefroot_response.json(),
                use_container_width=True
            )

        except requests.exceptions.RequestException as error:
            st.error(
                f"Could not retrieve information for "
                f"{fruit_chosen}: {error}"
            )

    # Submit order
    if st.button("Submit Order"):

        if not name_on_order.strip():

            st.warning("Please enter your name.")

        else:

            insert_query = """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                (INGREDIENTS, NAME_ON_ORDER)
                SELECT ?, ?
            """

            session.sql(
                insert_query,
                params=[
                    ingredients_string.strip(),
                    name_on_order.strip()
                ]
            ).collect()

            st.success(
                "Your Smoothie is ordered, "
                + name_on_order.strip()
                + "!",
                icon="✅"
            )
