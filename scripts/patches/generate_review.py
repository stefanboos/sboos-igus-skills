"""Local fix to Anthropic's eval viewer generator; see apply.py.

Upstream renders only known text extensions inline; extensionless outputs
(bash scripts like `cleanup-logs`) become download-only blobs, which makes
code review in the viewer impossible. This patch teaches embed_file to
render any UTF-8-decodable unknown file as inline text.

"""

TARGET = "anthropic-skill-creator/eval-viewer/generate_review.py"

UPSTREAM_BLOCK = '''    else:
        # Binary / unknown — base64 download link
        try:
            raw = path.read_bytes()
            b64 = base64.b64encode(raw).decode("ascii")
        except OSError:
            return {"name": path.name, "type": "error", "content": "(Error reading file)"}
        return {
            "name": path.name,
            "type": "binary",
            "mime": mime,
            "data_uri": f"data:{mime};base64,{b64}",
        }
'''

PATCHED_BLOCK = '''    else:
        try:
            raw = path.read_bytes()
        except OSError:
            return {"name": path.name, "type": "error", "content": "(Error reading file)"}
        # Extensionless scripts and other unknown files that decode as text
        # render inline instead of hiding behind a download link
        try:
            content = raw.decode("utf-8")
            if "\\x00" not in content:
                return {"name": path.name, "type": "text", "content": content}
        except UnicodeDecodeError:
            pass
        # Binary — base64 download link
        b64 = base64.b64encode(raw).decode("ascii")
        return {
            "name": path.name,
            "type": "binary",
            "mime": mime,
            "data_uri": f"data:{mime};base64,{b64}",
        }
'''

BLOCKS = [(UPSTREAM_BLOCK, PATCHED_BLOCK)]
