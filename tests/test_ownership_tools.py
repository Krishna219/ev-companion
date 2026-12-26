from app.tools.ownership_tools import OWNERSHIP_TOOLS

def main():
    for tool in OWNERSHIP_TOOLS:
        print(f"\nTool type: {type(tool)}")
        print(f"\nTool name: {tool.name}")
        print(f"\nDescription: {tool.description}")
        print(f"\nInput schema: {tool.args_schema.model_json_schema()}")

if __name__ == "__main__":
    main()

