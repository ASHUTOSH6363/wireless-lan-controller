from pathlib import Path
import re

root = Path(r"c:\Users\ashut\Downloads\Wireless-LAN-Controller-main\Wireless-LAN-Controller-main")
components = {
    'Advantages.jsx': 'advantages',
    'ApJoin.jsx': 'apJoin',
    'Architecture.jsx': 'architecture',
    'Capwap.jsx': 'capwap',
    'DiagnosticFieldGuide.jsx': 'diagnosticFieldGuide',
    'Ecosystem.jsx': 'ecosystem',
    'Footer.jsx': 'footer',
    'HighAvailibilty.jsx': 'highAvailability',
    'MediaResources.jsx': 'mediaResources',
    'Mobility.jsx': 'mobility',
    'Over.jsx': 'over',
    'Protocols.jsx': 'protocols',
    'RackOverview.jsx': 'rack',
    'Security.jsx': 'security',
    'Troubleshooting.jsx': 'troubleshooting',
    'WlanDeployment.jsx': 'wlanDeployment',
    'WlcPorts.jsx': 'wlcPorts',
    'WorkingProcess.jsx': 'workingProcess',
}

src_data = root / 'src' / 'data'
src_data.mkdir(parents=True, exist_ok=True)

for fname, data_name in components.items():
    path = root / 'src' / 'components' / fname
    if not path.exists():
        raise FileNotFoundError(f"Missing component: {path}")

    text = path.read_text(encoding='utf-8')
    original = text

    # Detect alias from useState, default to data_name
    m_state = re.search(r"const \[([A-Za-z0-9_]+),\s*([A-Za-z0-9_]+)\] = useState\(null\);", text)
    alias = m_state.group(1) if m_state else data_name

    # Remove React hook import lines if they're only useState/useEffect
    text = re.sub(r"^import \{[^}]*\buseState\b[^}]*\} from \"react\";\r?\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"^import \{[^}]*\buseEffect\b[^}]*\} from \"react\";\r?\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"^import \{\s*useState\s*,\s*useEffect\s*\} from \"react\";\r?\n", "", text, flags=re.MULTILINE)
    text = re.sub(r"^import \{\s*useEffect\s*,\s*useState\s*\} from \"react\";\r?\n", "", text, flags=re.MULTILINE)

    # Remove useState state initialization and useEffect fetch block
    if m_state:
        state_line = re.escape(m_state.group(0))
        text = re.sub(state_line + r"\r?\n", "", text, count=1)

    text = re.sub(
        r"\n?\s*useEffect\(\s*\(\)\s*=>\s*\{.*?\}\s*,\s*\[\s*\]\s*\)\s*;\r?\n",
        "\n",
        text,
        flags=re.DOTALL,
    )

    # Add data import after the last import line
    lines = text.splitlines()
    insert_index = 0
    for i, line in enumerate(lines):
        if not line.startswith('import '):
            insert_index = i
            break
    data_import = f'import {{ {data_name} as {alias} }} from "../data";'
    if data_import not in text:
        lines.insert(insert_index, data_import)
        text = '\n'.join(lines) + '\n'

    if text != original:
        path.write_text(text, encoding='utf-8')

# Create src/data/index.js with JSON imports
imports = []
exports = []
for key in sorted(set(components.values())):
    imports.append(f'import {key} from "../../server/data/{key}.json";')
    exports.append(key)

index_text = "\n".join(imports) + "\n\nexport {\n"
for name in exports:
    index_text += f"  {name},\n"
index_text += "};\n"
src_data.joinpath('index.js').write_text(index_text, encoding='utf-8')

# Update vite.config.js to use relative base
vite_path = root / 'vite.config.js'
vite_text = vite_path.read_text(encoding='utf-8')
if "base:" not in vite_text:
    vite_text = vite_text.replace(
        "export default defineConfig({\n  plugins: [react()],\n})",
        "export default defineConfig({\n  base: './',\n  plugins: [react()],\n})",
    )
vite_path.write_text(vite_text, encoding='utf-8')

# Update package.json for gh-pages
package_path = root / 'package.json'
package = package_path.read_text(encoding='utf-8')
package = re.sub(r'"devDependencies"\s*:\s*\{', '"devDependencies": {\n    "gh-pages": "^5.0.0",', package, count=1)
package = re.sub(
    r'"scripts"\s*:\s*\{',
    '"scripts": {\n    "predeploy": "npm run build",\n    "deploy": "gh-pages -d dist",',
    package,
    count=1,
)
package_path.write_text(package, encoding='utf-8')

print('Static data conversion complete.')
print('Created src/data/index.js and updated vite.config.js / package.json.')
