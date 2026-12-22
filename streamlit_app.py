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

# Get fruit options from Snowflake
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

# Submit smoothie order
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

# Display nutrition information for selected fruits
if ingredients_list:

    st.subheader("🍉 Smoothie Nutrition Information")

    # Map plural fruit names to API endpoint names
    fruit_name_mapping = {
        "elderberries": "elderberry",
        "strawberries": "strawberry",
        "blueberries": "blueberry",
        "raspberries": "raspberry",
        "blackberries": "blackberry"
    }

    # Fetch nutrition information for each selected fruit
    for fruit_chosen in ingredients_list:

        st.subheader(
            fruit_chosen + " Nutrition Information"
        )

        fruit_name = fruit_chosen.lower().replace(" ", "")

        # Handle plural fruit names
        fruit_name = fruit_name_mapping.get(
            fruit_name,
            fruit_name
        )

        try:
            # Call SmoothieFroot API dynamically
            smoothiefroot_response = requests.get(
                "https://my.smoothiefroot.com/api/fruit/"
                + fruit_name,
                timeout=15
            )

            smoothiefroot_response.raise_for_status()

            # Convert JSON response into DataFrame
            sf_df = st.dataframe(
                data=smoothiefroot_response.json(),
                use_container_width=True
            )

        except requests.RequestException:
            st.warning(
                f"Sorry, {fruit_chosen} is not in our database."
            )
