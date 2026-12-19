MOONXSHADOOW'S BEAT LAB - the app

First time:  double-click build_app.bat  -> makes "ShaDoOWs Studio.exe" + Desktop / Start menu shortcuts.
Then:        open "MooNxShaDoOW's Beat Lab" from the Desktop.
No .exe?     start_app.bat starts the same app in your browser.

What's in this folder
  ShaDoOWs Studio.exe   the launcher (built by build_app.bat): starts the studio hidden, opens the app window
                        (WebView2), reloads it if it ever comes up blank, stops everything when you close the window
  studio_app.py         the app's local server - calls the studio (..\studio_mcp.py) directly, 127.0.0.1 only.
                        The window shows at once; the studio engine warms up behind it and queued requests run
                        as soon as it's ready
  ui\                   the interface: index.html, app.css, app.js, builder.js (the Create page - everything by
                        clicking), mixer.js (the Mixer), preview.js (hover to hear), guide.js (the Guide page),
                        i18n.js (15 languages)
  launcher\             the launcher's source (Launcher.cs) - build_app.bat compiles it
  RULES.md              the developer notes behind the app (not shipped; people read the Guide page)
  app_settings.json     your settings (language, performance profile, accent) - made on first change
  app_history.json      what you asked and what came out (made by the app)
  albums.json           your albums (Library)
  webview_data\         the app window's own small browser data (made on first start)
  cache\                the app's cache (rebuilds itself)

Uses the studio's own Python (..\.venv) - nothing extra to install.
More free instruments: ..\get_more_samples.bat (CC0, asks before downloading).
Keep the folder tidy: ..\tidy_studio.bat (moves retired files to _to_delete; deletes only after you type DELETE).
