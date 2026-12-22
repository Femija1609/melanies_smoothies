
import streamlit as st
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

# Get fruit options
my_dataframe = (
    session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS")
    .select(col("FRUIT_NAME"))
)

# Convert fruit names into a Python list
fruit_options = [
    row["FRUIT_NAME"] for row in my_dataframe.collect()
]

# Select ingredients (maximum 5)
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_options,
    max_selections=5
)

# Submit order
if ingredients_list:

    time_to_insert = st.button("Submit Order")

    if time_to_insert:

        if not name_on_order.strip():
            st.warning("Please enter your name.")

        else:
            ingredients_string = " ".join(ingredients_list)

            # Build INSERT statement safely
            insert_query = """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                (INGREDIENTS, NAME_ON_ORDER)
                SELECT ?, ?
            """

            session.sql(
                insert_query,
                params=[ingredients_string, name_on_order.strip()]
            ).collect()

            st.success(
                "Your Smoothie is ordered, " + name_on_order + "!",
                icon="✅"
            )



# Get SmoothieFroot API information
import requests

smoothiefroot_response = requests.get(
    "https://my.smoothiefroot.com/api/fruit/watermelon"
)

sf_df = st.dataframe(
    data=smoothiefroot_response.json(),
    use_container_width=True
)
