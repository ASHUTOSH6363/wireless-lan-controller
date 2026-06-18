from pathlib import Path
import re

root = Path(r"c:\Users\ashut\Downloads\Wireless-LAN-Controller-main\Wireless-LAN-Controller-main")
mapping = {
    'Advantages.jsx': 'import { advantages as data } from "../data";',
    'ApJoin.jsx': 'import { apJoin as data } from "../data";',
    'Architecture.jsx': 'import { architecture as architecture } from "../data";',
    'Capwap.jsx': 'import { capwap as data } from "../data";',
    'DiagnosticFieldGuide.jsx': 'import { diagnosticFieldGuide as guide } from "../data";',
    'Ecosystem.jsx': 'import { ecosystem as ecosystem } from "../data";',
    'Footer.jsx': 'import { footer as footer } from "../data";',
    'HighAvailibilty.jsx': 'import { highAvailability as data } from "../data";',
    'MediaResources.jsx': 'import { mediaResources as data } from "../data";',
    'Mobility.jsx': 'import { mobility as data } from "../data";',
    'Over.jsx': 'import { over as overview } from "../data";',
    'Protocols.jsx': 'import { protocols as data } from "../data";',
    'RackOverview.jsx': 'import { rack as rackData } from "../data";',
    'Security.jsx': 'import { security as data } from "../data";',
    'Troubleshooting.jsx': 'import { troubleshooting as data } from "../data";',
    'WlanDeployment.jsx': 'import { wlanDeployment as data } from "../data";',
    'WlcPorts.jsx': 'import { wlcPorts as data } from "../data";',
    'WorkingProcess.jsx': 'import { workingProcess as data } from "../data";',
}

for fname, data_import in mapping.items():
    path = root / 'src' / 'components' / fname
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}")
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()
    import_lines = []
    rest = []
    in_imports = True
    for line in lines:
        if in_imports and line.startswith('import '):
            import_lines.append(line)
        else:
            in_imports = False
            rest.append(line)

    cleaned = []
    for line in import_lines:
        if re.match(r'^import\s*\{\s*$', line):
            continue
        if re.match(r'^import \{.*\} from "\.\./data";$', line):
            continue
        cleaned.append(line)

    used_hooks = []
    body = "\n".join(rest)
    if re.search(r'\buseState\b', body):
        used_hooks.append('useState')
    if re.search(r'\buseEffect\b', body):
        used_hooks.append('useEffect')

    react_import_idx = None
    for i, line in enumerate(cleaned):
        if re.match(r'^import\s+\{.*\}\s+from "react";$', line):
            react_import_idx = i
            break
    if used_hooks:
        if react_import_idx is not None:
            existing = cleaned[react_import_idx]
            names = re.findall(r'\b[a-zA-Z0-9_]+\b', existing)
            # remove 'import', 'from', 'react'
            names = [n for n in names if n not in ('import', 'from', 'react')]
            for hook in used_hooks:
                if hook not in names:
                    names.append(hook)
            cleaned[react_import_idx] = f'import {{ {", ".join(names)} }} from "react";'
        else:
            cleaned.insert(0, f'import {{ {", ".join(used_hooks)} }} from "react";')

    cleaned.append(data_import)
    seen = set()
    final_imports = []
    for line in cleaned:
        if line not in seen:
            final_imports.append(line)
            seen.add(line)

    new_text = "\n".join(final_imports + [''] + rest).strip() + '\n'
    path.write_text(new_text, encoding='utf-8')
    print(f'Fixed {fname}')
