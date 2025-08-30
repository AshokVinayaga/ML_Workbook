# mcp_server.py
from flask import Flask, request, jsonify

app = Flask(__name__)

# Fake product data (in real case, this would come from Odoo ORM)
PRODUCTS = {
    "Laptop123": {"stock": 42, "sales": 150},
    "Mouse456": {"stock": 200, "sales": 400},
    "Keyboard789": {"stock": 75, "sales": 250},
}

@app.route("/tools", methods=["GET"])
def list_tools():
    """Return the tools this MCP server supports"""
    return jsonify({
        "tools": [
            {
                "name": "get_product_stock",
                "description": "Fetch current stock for a product by code",
                "input_schema": {
                    "type": "object",
                    "properties": {"product_code": {"type": "string"}},
                    "required": ["product_code"]
                }
            },
            {
                "name": "list_top_selling_products",
                "description": "Get top selling products",
                "input_schema": {
                    "type": "object",
                    "properties": {"limit": {"type": "integer", "default": 5}}
                }
            }
        ]
    })

@app.route("/call_tool", methods=["POST"])
def call_tool():
    """Execute a tool based on input from the model"""
    data = request.json
    tool = data.get("tool")
    args = data.get("arguments", {})

    if tool == "get_product_stock":
        code = args.get("product_code")
        product = PRODUCTS.get(code)
        if product:
            return jsonify({"stock": product["stock"]})
        return jsonify({"error": "Product not found"}), 404

    elif tool == "list_top_selling_products":
        limit = args.get("limit", 5)
        sorted_products = sorted(PRODUCTS.items(), key=lambda x: x[1]["sales"], reverse=True)
        top = [{"product": p, "sales": info["sales"]} for p, info in sorted_products[:limit]]
        return jsonify(top)

    return jsonify({"error": "Unknown tool"}), 400


if __name__ == "__main__":
    app.run(port=5000, debug=True)
