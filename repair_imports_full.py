from pathlib import Path
import re

root = Path(r"c:\Users\ashut\Downloads\Wireless-LAN-Controller-main\Wireless-LAN-Controller-main")

alias_map = {
    'Advantages.jsx': ('advantages', 'data'),
    'ApJoin.jsx': ('apJoin', 'data'),
    'Architecture.jsx': ('architecture', 'architecture'),
    'Capwap.jsx': ('capwap', 'data'),
    'DiagnosticFieldGuide.jsx': ('diagnosticFieldGuide', 'guide'),
    'Ecosystem.jsx': ('ecosystem', 'ecosystem'),
    'Footer.jsx': ('footer', 'footer'),
    'HighAvailibilty.jsx': ('highAvailability', 'data'),
    'MediaResources.jsx': ('mediaResources', 'data'),
    'Mobility.jsx': ('mobility', 'data'),
    'Over.jsx': ('over', 'overview'),
    'Protocols.jsx': ('protocols', 'data'),
    'RackOverview.jsx': ('rack', 'rackData'),
    'Security.jsx': ('security', 'data'),
    'Troubleshooting.jsx': ('troubleshooting', 'data'),
    'WlanDeployment.jsx': ('wlanDeployment', 'data'),
    'WlcPorts.jsx': ('wlcPorts', 'data'),
    'WorkingProcess.jsx': ('workingProcess', 'data'),
}

icon_regex = re.compile(r'\bFa[A-Za-z0-9_]+\b')
react_import_regex = re.compile(r'import \{([^}]*)\} from "react";')
icons_import_regex = re.compile(r'import \{([^}]*)\} from "react-icons/fa";')

def normalize_import(stmt):
    stmt = re.sub(r"\s+", " ", stmt).strip()
    if stmt.startswith('import {') and 'from "react-icons/fa"' in stmt:
        names = icon_regex.findall(stmt)
        return f'import {{ {", ".join(sorted(set(names))) } } from "react-icons/fa";'
    if stmt.startswith('import {') and 'from "../data"' in stmt:
        return stmt
    if stmt.startswith('import {') and 'from "react"' in stmt:
        names = re.findall(r'\b[a-zA-Z0-9_]+\b', stmt)
        names = [n for n in names if n not in ('import', 'from', 'react')]
        return f'import {{ {", ".join(sorted(set(names))) } } from "react";'
    return stmt

for path in sorted((root / 'src' / 'components').glob('*.jsx')):
    fname = path.name
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()

    import_stmts = []
    body_lines = []
    current = None
    blank_after_imports = False

    for line in lines:
        stripped = line.strip()
        if current is None:
            if stripped.startswith('import '):
                current = stripped
                if stripped.endswith(';'):
                    import_stmts.append(current)
                    current = None
                continue
            if stripped == '':
                if not import_stmts:
                    continue
                blank_after_imports = True
                body_lines.append(line)
                continue
            body_lines.append(line)
            continue
        else:
            current += ' ' + stripped
            if stripped.endswith(';'):
                import_stmts.append(current)
                current = None
            continue

    if current is not None:
        import_stmts.append(current)

    cleaned = []
    seen = set()
    for stmt in import_stmts:
        if 'from "../data"' in stmt or 'from "react-icons/fa"' in stmt or 'from "react"' in stmt:
            normalized = normalize_import(stmt)
            if normalized not in seen:
                seen.add(normalized)
                cleaned.append(normalized)
        else:
            if stmt not in seen:
                seen.add(stmt)
                cleaned.append(stmt)

    if fname in alias_map:
        data_name, alias = alias_map[fname]
        data_stmt = f'import {{ {data_name} as {alias} }} from "../data";'
        if data_stmt not in seen:
            cleaned.append(data_stmt)
            seen.add(data_stmt)

    body = '\n'.join(body_lines)
    hooks = []
    if re.search(r'\buseState\b', body):
        hooks.append('useState')
    if re.search(r'\buseEffect\b', body):
        hooks.append('useEffect')

    if hooks:
        react_idx = None
        for idx, stmt in enumerate(cleaned):
            if 'from "react"' in stmt:
                react_idx = idx
                break
        if react_idx is not None:
            existing = cleaned[react_idx]
            names = re.findall(r'\b[a-zA-Z0-9_]+\b', existing)
            names = [n for n in names if n not in ('import', 'from', 'react')]
            for hook in hooks:
                if hook not in names:
                    names.append(hook)
            cleaned[react_idx] = f'import {{ {", ".join(sorted(set(names))) } } from "react";'
        else:
            cleaned.insert(0, f'import {{ {", ".join(sorted(set(hooks))) } } from "react";')

    new_text = '\n'.join(cleaned).replace('} }', '}}') + '\n\n' + '\n'.join(body_lines).lstrip() + '\n'
    path.write_text(new_text, encoding='utf-8')
    print(f'Repaired {fname}')
