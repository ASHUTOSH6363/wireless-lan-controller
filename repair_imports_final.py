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

icon_regex = re.compile(r"\bFa[A-Za-z0-9_]+\b")
react_icon_import = 'import { %s } from "react-icons/fa";'
react_import_prefix = 'import { %s } from "react";'

def normalize_import(stmt):
    stmt = re.sub(r"\s+", " ", stmt).strip()
    if stmt.startswith('import {') and 'from "react-icons/fa"' in stmt:
        icons = icon_regex.findall(stmt)
        icons = sorted(set(icons))
        return react_icon_import % ", ".join(icons)
    if stmt.startswith('import {') and 'from "../data"' in stmt:
        return stmt
    if stmt.startswith('import {') and 'from "react"' in stmt:
        names = re.findall(r"\b[a-zA-Z0-9_]+\b", stmt)
        names = [n for n in names if n not in ('import', 'from', 'react')]
        names = sorted(set(names))
        return react_import_prefix % ", ".join(names)
    return stmt

for path in sorted((root / 'src' / 'components').glob('*.jsx')):
    fname = path.name
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()

    import_stmts = []
    body_lines = []
    current = None
    in_header = True

    for line in lines:
        stripped = line.strip()
        if in_header:
            if stripped.startswith('import '):
                current = stripped
                if stripped.endswith(';'):
                    import_stmts.append(current)
                    current = None
                continue
            if current is not None:
                current += ' ' + stripped
                if stripped.endswith(';'):
                    import_stmts.append(current)
                    current = None
                continue
            if stripped == '' or stripped.startswith('Fa') or stripped == '} from "react-icons/fa";' or stripped == 'import {' or stripped.startswith('import {') and not stripped.endswith(';'):
                continue
            in_header = False
            body_lines.append(line)
        else:
            body_lines.append(line)

    if current is not None:
        import_stmts.append(current)

    cleaned = []
    seen = set()
    for stmt in import_stmts:
        norm = normalize_import(stmt)
        if norm and norm not in seen:
            seen.add(norm)
            cleaned.append(norm)

    # Add data import if needed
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
        react_stmt = None
        for idx, stmt in enumerate(cleaned):
            if 'from "react"' in stmt:
                react_stmt = stmt
                break
        if react_stmt:
            names = re.findall(r"\b[a-zA-Z0-9_]+\b", react_stmt)
            names = [n for n in names if n not in ('import', 'from', 'react')]
            for hook in hooks:
                if hook not in names:
                    names.append(hook)
            names = sorted(set(names))
            cleaned[idx] = react_import_prefix % ", ".join(names)
        else:
            cleaned.insert(0, react_import_prefix % ", ".join(sorted(set(hooks))))

    # Ensure react-icons import is added if there are icons used
    icons_used = sorted(set(icon_regex.findall(body)))
    if icons_used:
        icon_stmt = react_icon_import % ", ".join(icons_used)
        if icon_stmt not in seen:
            cleaned.append(icon_stmt)
            seen.add(icon_stmt)

    new_text = '\n'.join(cleaned) + '\n\n' + '\n'.join(body_lines).lstrip() + '\n'
    path.write_text(new_text, encoding='utf-8')
    print(f'Repaired {fname}')
