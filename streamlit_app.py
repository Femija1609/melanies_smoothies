
import streamlit as st
import requests
from snowflake.snowpark.functions import col

# -----------------------------------
# Page Title
# -----------------------------------

st.title("🥤 Customize Your Smoothie! 🥤")
st.write("Choose the fruits you want in your custom Smoothie!")

# -----------------------------------
# Customer Name
# -----------------------------------

name_on_order = st.text_input("Name on Smoothie:")

st.write("The name on your Smoothie will be:", name_on_order)

# -----------------------------------
# Connect to Snowflake
# -----------------------------------

cnx = st.connection("snowflake")
session = cnx.session()

# -----------------------------------
# Get Fruit Options
# -----------------------------------

my_dataframe = (
    session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS")
    .select(col("FRUIT_NAME"), col("SEARCH_ON"))
)

fruit_rows = my_dataframe.collect()

# Create fruit name and API name mapping
fruit_mapping = {
    row["FRUIT_NAME"]: row["SEARCH_ON"]
    for row in fruit_rows
}

fruit_options = list(fruit_mapping.keys())

# -----------------------------------
# Select Ingredients
# -----------------------------------

ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_options,
    max_selections=5
)

# -----------------------------------
# Display Nutrition Information
# -----------------------------------

if ingredients_list:

    ingredients_string = " ".join(ingredients_list)

    st.subheader("Your Selected Fruits' Nutrition Information")

    for fruit_chosen in ingredients_list:

        # Get API-compatible fruit name
        fruit_search_name = fruit_mapping[fruit_chosen]

        # Display fruit heading
        st.subheader(fruit_chosen + " Nutrition Information")

        try:
            # Call SmoothieFroot API
            api_url = (
                "https://my.smoothiefroot.com/api/fruit/"
                + fruit_search_name.lower().replace(" ", "")
            )

            smoothiefroot_response = requests.get(
                api_url,
                timeout=15
            )

            smoothiefroot_response.raise_for_status()

            # Convert JSON response into DataFrame
            sf_df = st.dataframe(
                data=smoothiefroot_response.json(),
                use_container_width=True
            )

        except requests.exceptions.RequestException as error:
            st.error(
                f"Could not retrieve information for "
                f"{fruit_chosen}: {error}"
            )

        except ValueError:
            st.error(
                f"Invalid JSON response for {fruit_chosen}."
            )

    # -----------------------------------
    # Submit Order
    # -----------------------------------

    time_to_insert = st.button("Submit Order")

    if time_to_insert:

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
                    ingredients_string,
                    name_on_order.strip()
                ]
            ).collect()

            st.success(
                "Your Smoothie is ordered, "
                + name_on_order.strip()
                + "!",
                icon="✅"
            )
