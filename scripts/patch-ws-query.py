from pathlib import Path

path = Path("transport/v2raywebsocket/client.go")
source = path.read_text()
old = "\trequestURL.Path = options.Path\n\terr := badhttp.URLSetPath(&requestURL, options.Path)"
new = "\tpath, rawQuery, hasQuery := strings.Cut(options.Path, \"?\")\n\trequestURL.RawQuery = rawQuery\n\trequestURL.ForceQuery = hasQuery && rawQuery == \"\"\n\terr := badhttp.URLSetPath(&requestURL, path)"
if source.count(old) != 1:
    raise SystemExit("Unexpected WebSocket URL parsing anchor")
path.write_text(source.replace(old, new, 1))
