"""Fetches Microsoft's WebView2 SDK once (the free, official package from nuget.org, BSD-licensed) and puts the three
files the native window needs next to ShaDoOWs Studio.exe:
  Microsoft.Web.WebView2.Core.dll, Microsoft.Web.WebView2.WinForms.dll, WebView2Loader.dll (64-bit).
Run by build_app.bat. Nothing else is downloaded or installed (the WebView2 runtime itself is part of Windows).
One exact version, and its SHA-512 (as nuget.org's own catalogue states it) is compared before anything in it is opened."""
import hashlib
import io
import os
import sys
import urllib.request
import zipfile

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEED = ["Microsoft.Web.WebView2.Core.dll", "Microsoft.Web.WebView2.WinForms.dll", "WebView2Loader.dll"]
VERSION = "1.0.4402.50"
SHA512 = "e36e2b9865345be9bbe06dc733ab3e32f3c365af2119d22c53ceef4605439332" \
         "a0ebbab91e9dadeeabb37445d6aa1d4a9287d41e4720c078f6759b6cd5f0d1d1"


def main():
    if all(os.path.exists(os.path.join(APP, n)) for n in NEED):
        print("WebView2 SDK: already here")
        return 0
    url = f"https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/{VERSION}/microsoft.web.webview2.{VERSION}.nupkg"
    print("Getting the WebView2 SDK from nuget.org (one time, about 10 MB)...")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ShaDoOWs-Studio"}), timeout=120) as r:
        data = r.read()
    if hashlib.sha512(data).hexdigest() != SHA512:
        print("The download isn't the tested file (damaged on the way, or changed) - it was thrown away. Run Setup -> Repair to try again.")
        return 1
    z = zipfile.ZipFile(io.BytesIO(data))
    names = z.namelist()

    def pick(fname, prefer):
        hits = [n for n in names if n.lower().endswith("/" + fname.lower())]
        for p in prefer:
            for n in hits:
                if p in n.lower():
                    return n
        return hits[0] if hits else None

    got = {}
    for f in NEED[:2]:
        got[f] = pick(f, ["lib/net462/", "lib/net45/", "lib/net4"])
    got["WebView2Loader.dll"] = pick("WebView2Loader.dll", ["runtimes/win-x64/native/"])
    for f, src in got.items():
        if not src:
            print("Not found in the package:", f)
            return 1
        with open(os.path.join(APP, f), "wb") as fh:
            fh.write(z.read(src))
        print("  ", f, "<-", src)
    print("WebView2 SDK: ready")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print("Couldn't get the WebView2 SDK:", e)
        sys.exit(1)
