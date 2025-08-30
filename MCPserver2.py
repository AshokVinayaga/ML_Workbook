# mcp_server_dynamic.py
import os
import re
from flask import Flask, request, jsonify

app = Flask(__name__)

# Path to your Odoo addons folder
ADDONS_PATH = "/home/ashokkumar/dovetail/dovetail"
#gggduud
@app.route("/tools", methods=["GET"])
def list_tools():
    return jsonify({
        "tools": [
            {
                "name": "find_inherits",
                "description": "Find all modules that inherit a given Odoo model",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "model_name": {"type": "string"}
                    },
                    "required": ["model_name"]
                }
            }
        ]
    })

@app.route("/call_tool", methods=["POST"])
def call_tool():
    data = request.json
    tool = data.get("tool")
    args = data.get("arguments", {})

    if tool == "find_inherits":
        model_name = args.get("model_name")
        results = []

        # Walk through addon folders
        for root, _, files in os.walk(ADDONS_PATH):
            for file in files:
                if file.endswith(".py"):
                    path = os.path.join(root, file)
                    try:
                        with open(path, "r", encoding="utf-8") as f:
                            content = f.read()
                            # Look for _inherit = 'product.product'
                            if re.search(r"_inherit\s*=\s*[\"']" + re.escape(model_name) + r"[\"']", content):
                                module_name = path.split(os.sep)[-3]  # guess module folder
                                results.append({"module": module_name, "path": path})
                    except Exception as e:
                        results.append({"error": str(e), "path": path})

        return jsonify(results)

    return jsonify({"error": "Unknown tool"}), 400


if __name__ == "__main__":
    app.run(port=5000, debug=True)
