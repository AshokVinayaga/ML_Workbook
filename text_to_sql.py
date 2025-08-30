from transformers import pipeline

# Initialize the text-to-text generation pipeline with a specialized model
text2sql = pipeline("text2text-generation", model="suriya7/t5-base-text-to-sql")

# Your natural language query
question = "Show all employees with salary greater than $50000"

# Generate the SQL query
# The model expects a prefix "translate English to SQL: "
sql_query = text2sql(f"translate English to SQL: {question}")

print(sql_query[0]['generated_text'])
