"""Build the daily email (HTML + plain text) for one date from stories.json.

Usage: python3 scripts/email_html.py YYYY-MM-DD [stories.json] [outdir]
Writes OUTDIR/email.html and OUTDIR/email.txt and prints the subject line.
"""
import datetime as dt
import html
import json
import os
import sys

SITE = "https://beau11627.github.io/five-stories/"
UNSUB = SITE + "?unsubscribe=1#subscribe"


def main():
    day = sys.argv[1]
    src = sys.argv[2] if len(sys.argv) > 2 else "stories.json"
    outdir = sys.argv[3] if len(sys.argv) > 3 else "."
    with open(src, encoding="utf-8") as fh:
        stories = sorted([s for s in json.load(fh) if s.get("date") == day], key=lambda s: s.get("n", 0))
    if not stories:
        raise SystemExit("no stories for " + day)
    pretty = dt.date.fromisoformat(day).strftime("%A, %B %-d, %Y")
    subject = "Five Stories a Day · " + dt.date.fromisoformat(day).strftime("%b %-d") + ": " + stories[0]["title"]
    e = html.escape

    parts = [
        '<div style="max-width:640px;margin:0 auto;font-family:Georgia,serif;font-size:17px;line-height:1.6;color:#191919">',
        '<h1 style="font-size:28px;margin:0 0 4px">Five stories a day</h1>',
        '<p style="margin:0 0 20px;color:#5d5d5a;font-family:Helvetica,Arial,sans-serif;font-size:14px">%s · <a href="%s" style="color:#5d5d5a">Read on the web</a></p>' % (e(pretty), SITE),
        '<ol style="margin:0 0 28px;padding-left:20px;font-family:Helvetica,Arial,sans-serif;font-size:15px">',
    ]
    for s in stories:
        parts.append('<li><a href="#%s" style="color:#191919">%s</a> <span style="color:#5d5d5a">(%s)</span></li>' % (e(s["id"]), e(s["title"]), e(s.get("label", ""))))
    parts.append("</ol>")
    txt = ["FIVE STORIES A DAY", pretty, SITE, ""]
    for i, s in enumerate(stories, 1):
        url = (s.get("src") or {}).get("url", "")
        stitle = (s.get("src") or {}).get("title", url)
        parts.append('<hr style="border:0;border-top:1px solid #e3e2de;margin:28px 0">')
        parts.append('<p id="%s" style="margin:0 0 6px;font-family:Helvetica,Arial,sans-serif;font-size:13px;font-weight:bold;color:#5d5d5a;text-transform:uppercase;letter-spacing:.04em">%s · %s</p>' % (e(s["id"]), e(s.get("label", "")), e(s.get("kind", ""))))
        parts.append('<h2 style="font-size:24px;line-height:1.2;margin:0 0 10px">%s</h2>' % e(s["title"]))
        parts.append('<p style="margin:0 0 14px;font-style:italic">%s</p>' % e(s.get("hook", "")))
        for p in s.get("body", []):
            parts.append('<p style="margin:0 0 14px">%s</p>' % e(p))
        if s.get("why"):
            parts.append('<p style="background:#f5f4f0;padding:12px 14px;border-radius:4px;font-size:16px"><b style="font-family:Helvetica,Arial,sans-serif;font-size:13px">Why it matters</b><br>%s</p>' % e(s["why"]))
        if url.startswith("https://"):
            parts.append('<p style="font-family:Helvetica,Arial,sans-serif;font-size:14px;color:#5d5d5a">Source: <a href="%s" style="color:#5d5d5a">%s</a></p>' % (e(url), e(stitle)))
        txt += ["", "%d. %s  [%s · %s]" % (i, s["title"], s.get("label", ""), s.get("kind", "")), "", s.get("hook", ""), ""]
        txt += [p + "\n" for p in s.get("body", [])]
        if s.get("why"):
            txt.append("Why it matters: " + s["why"])
        if url:
            txt.append("Source: %s %s" % (stitle, url))
    parts.append('<hr style="border:0;border-top:2px solid #191919;margin:32px 0 12px">')
    parts.append('<p style="font-family:Helvetica,Arial,sans-serif;font-size:13px;color:#5d5d5a">You get this because you subscribed at <a href="%s" style="color:#5d5d5a">Five Stories a Day</a>. Stories are written by Claude from the linked sources. <a href="%s" style="color:#5d5d5a">Unsubscribe</a></p></div>' % (SITE, UNSUB))
    txt += ["", "--", "You get this because you subscribed at " + SITE, "Unsubscribe: " + UNSUB]

    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "email.html"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))
    with open(os.path.join(outdir, "email.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(txt))
    print(subject)


if __name__ == "__main__":
    main()
