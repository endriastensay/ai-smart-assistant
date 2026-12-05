from pathlib import Path
from llama_cloud import LlamaCloud

# 1. Paste your EU API key directly here
API_KEY = "llx-2RT2GInpbUtpjkhDV7REMVxc9QD5dwI8op6JmaI9qIwoJhEW"  # Replace with your actual API key

# 2. Initialize client explicitly with the API subdomain
client = LlamaCloud(
    api_key=API_KEY,
    base_url="https://api.cloud.eu.llamaindex.ai",
)

print("Calling endpoint:", client.base_url)

# 3. Locate Lab-2 Exercise.pdf
base_dir = Path(__file__).parent
pdf_path = base_dir / "Lab-2 Exercise.pdf"
output_path = base_dir / "Lab-2_Exercise_output.md"

print(f"Uploading and parsing '{pdf_path.name}'...")

# 4. Upload and parse
file = client.files.create(file=pdf_path, purpose="parse")

result = client.parsing.parse(
    file_id=file.id,
    tier="agentic",
    version="latest",
    expand=["markdown"],
)

# 5. Save result
full_markdown = "\n\n".join(page.markdown for page in result.markdown.pages)
output_path.write_text(full_markdown, encoding="utf-8")

print(f"Done! Open '{output_path.name}' in VS Code.")
