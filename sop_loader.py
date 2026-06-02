import os

def load_sops(folder="sop_docs"):
    """
    Load all SOP files from the given folder.
    Returns a dictionary: {sop_title: content}
    """
    sops = {}
    
    if not os.path.exists(folder):
        print(f"Folder '{folder}' not found! Create it and add SOP files.")
        return sops

    for file in os.listdir(folder):
        filepath = os.path.join(folder, file)
        if os.path.isfile(filepath) and file.lower().endswith(('.txt', '.docx')):
            title = os.path.splitext(file)[0]  # filename without extension
            try:
                if file.lower().endswith('.txt'):
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                elif file.lower().endswith('.docx'):
                    import docx
                    doc = docx.Document(filepath)
                    content = "\n".join([p.text for p in doc.paragraphs])
                sops[title] = content
            except Exception as e:
                print(f"Error reading {file}: {e}")
    return sops

# Example usage
if __name__ == "__main__":
    all_sops = load_sops()
    for title, content in all_sops.items():
        print(f"--- {title} ---")
        print(content[:200], "...\n")  # print first 200 chars
