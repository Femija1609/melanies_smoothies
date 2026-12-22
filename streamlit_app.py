import streamlit as st
import requests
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

    if st.button("Submit Order"):

        if not name_on_order.strip():
            st.warning("Please enter your name.")

        else:
            ingredients_string = " ".join(ingredients_list)

            # Insert order safely into Snowflake
            insert_query = """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                (INGREDIENTS, NAME_ON_ORDER)
                SELECT ?, ?
            """

            session.sql(
                insert_query,
                params=[
                    ingredients_string,
                    name_on_order.strip()
                ]
            ).collect()

            st.success(
                "Your Smoothie is ordered, "
                + name_on_order.strip() + "!",
                icon="✅"
            )

# Display nutrition information
if ingredients_list:

    st.subheader("🍉 Smoothie Nutrition Information")

    # Map plural names to API endpoint names
    fruit_name_mapping = {
        "elderberries": "elderberry",
        "strawberries": "strawberry",
        "blueberries": "blueberry",
        "raspberries": "raspberry",
        "blackberries": "blackberry"
    }

    for fruit_chosen in ingredients_list:

        st.write("Nutrition information for:", fruit_chosen)

        fruit_name = fruit_chosen.lower().replace(" ", "")

        # Convert plural names to singular API endpoints
        fruit_name = fruit_name_mapping.get(
            fruit_name,
            fruit_name
        )

        try:
            smoothiefroot_response = requests.get(
                f"https://my.smoothiefroot.com/api/fruit/{fruit_name}",
                timeout=15
            )

            smoothiefroot_response.raise_for_status()

            # Convert JSON response into DataFrame
            sf_df = st.dataframe(
                data=smoothiefroot_response.json(),
                use_container_width=True
            )

        except requests.RequestException as error:
            st.error(
                f"Could not retrieve information for "
                f"{fruit_chosen}: {error}"
            )
