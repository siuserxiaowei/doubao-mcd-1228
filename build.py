#!/usr/bin/env python3
"""Zero-dependency static builder: src/ -> root index.html, styles.css, app.js, data.js."""
import html
import json
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DATA = SRC / "data"


def esc(s: str) -> str:
    return html.escape(str(s or ""), quote=True)


def render_avatar(slug: str, name: str, cls: str = "avatar-card", size: int = 46) -> str:
    av_path = ROOT / "assets" / "avatars" / f"{slug}.jpg"
    if av_path.exists() and av_path.stat().st_size > 500:
        return (
            f'<img class="avatar {cls}" src="assets/avatars/{esc(slug)}.jpg" '
            f'alt="{esc(name)}" width="{size}" height="{size}" loading="lazy" decoding="async">'
        )
    initial = (name or "?")[0]
    return f'<span class="avatar avatar-fallback {cls}" aria-hidden="true">{esc(initial)}</span>'


def render_roundtable(creators):
    out = []
    for idx, c in enumerate([x for x in creators if x.get("is_roundtable")], 1):
        links_html = []
        for lk in c.get("links", [])[:3]:
            links_html.append(
                f'<a class="link-chip" href="{esc(lk["url"])}" target="_blank" rel="noopener noreferrer">{esc(lk["label"])} ↗</a>'
            )
        if c.get("copy_handle"):
            links_html.append(
                f'<button type="button" class="copy-chip" data-copy="{esc(c["copy_handle"])}" data-copy-label="{esc(c.get("copy_label", c["copy_handle"]))}">复制公众号</button>'
            )
        alias_line = f'群名：{c["group_name"]}' if c["group_name"] != c["name"] else "圆桌联创嘉宾"
        av = render_avatar(c["id"], c["name"], "avatar-rt", 44)
        out.append(
            f"""<article class="rt-card">
  <span class="rt-badge">圆桌 #{idx:02d}</span>
  <div class="rt-head">
    {av}
    <div>
      <h3 class="rt-name">{esc(c["name"])}</h3>
      <p class="rt-alias">{esc(alias_line)}</p>
    </div>
  </div>
  <p class="rt-bio">{esc(c["one_liner"])}</p>
  <div class="rt-links">{"".join(links_html)}</div>
</article>"""
        )
    return "\n".join(out)


def render_creators(creators):
    out = []
    for c in creators:
        search_blob = " ".join(
            [
                c["name"],
                c["group_name"],
                c["role"],
                c["one_liner"],
                " ".join(c.get("tags", [])),
                " ".join(c.get("platform_keys", [])),
                " ".join(c.get("primary_platforms", [])),
                c.get("copy_handle", ""),
            ]
        )
        tracks_attr = "|".join(c.get("tracks", []))
        plats_attr = "|".join(c.get("platform_keys", []))

        plat_chips = "".join(
            f'<span class="platform-chip">{esc(p)}</span>' for p in c.get("primary_platforms", [])[:4]
        )
        action_chips = []
        for lk in c.get("links", []):
            action_chips.append(
                f'<a class="link-chip" href="{esc(lk["url"])}" target="_blank" rel="noopener noreferrer">{esc(lk["label"])} ↗</a>'
            )
        if c.get("copy_handle"):
            action_chips.append(
                f'<button type="button" class="copy-chip" data-copy="{esc(c["copy_handle"])}" data-copy-label="{esc(c.get("copy_label", c["copy_handle"]))}">复制：{esc(c["copy_handle"])}</button>'
            )

        group_tag = (
            f'<span class="card-group-tag">群昵称：{esc(c["group_name"])}</span>'
            if c["group_name"] != c["name"]
            else ""
        )
        av = render_avatar(c["id"], c["name"], "avatar-card", 46)
        out.append(
            f"""<article class="creator-card" data-id="{esc(c["id"])}" data-tracks="{esc(tracks_attr)}" data-platforms="{esc(plats_attr)}" data-search="{esc(search_blob)}">
  <div class="card-top">
    <div class="card-identity">
      {av}
      <div class="card-name-wrap">
        <h3 class="card-name">{esc(c["name"])}</h3>
        {group_tag}
      </div>
    </div>
    <button type="button" class="met-btn" aria-pressed="false">+ 互关打卡</button>
  </div>
  <p class="card-role">{esc(c["role"])}</p>
  <p class="card-bio">{esc(c["one_liner"])}</p>
  <div class="card-platforms">{plat_chips}</div>
  <div class="card-actions">{"".join(action_chips)}</div>
</article>"""
        )
    return "\n".join(out)


def render_pending(pending):
    out = []
    for x in pending:
        av = render_avatar(x.get("id", ""), x["group_name"], "avatar-sm", 36)
        out.append(
            f'<div class="pending-item">{av}<div class="pending-text"><strong>{esc(x["group_name"])}</strong><span>{esc(x["clue"])}</span></div></div>'
        )
    return "\n".join(out)


def render_organizers(organizers):
    out = []
    for x in organizers:
        av = render_avatar(x.get("id", ""), x["name"], "avatar-sm", 36)
        out.append(
            f'<div class="organizer-item">{av}<div class="pending-text"><strong>{esc(x["name"])}</strong><span>{esc(x["role"])}</span></div></div>'
        )
    return "\n".join(out)


def render_skills(skills):
    out = []
    for s in skills:
        out.append(
            f"""<article class="skill-card">
  <div class="skill-head">
    <span class="skill-id">{esc(s["id"])}</span>
    <span class="skill-cat">{esc(s["category"])}</span>
  </div>
  <h3>{esc(s["name"])}</h3>
  <p class="skill-author">作者：{esc(s["author"])}</p>
  <p class="skill-desc">{esc(s["summary"])}</p>
  <div class="card-actions">
    <a class="link-chip" href="{esc(s["url"])}" target="_blank" rel="noopener noreferrer">直达项目 ↗</a>
    <button type="button" class="copy-chip" data-copy="{esc(s["repo"])}" data-copy-label="{esc(s["name"])} 仓库地址">复制链接</button>
  </div>
</article>"""
        )
    return "\n".join(out)


def render_products(products):
    out = []
    for p in products:
        out.append(
            f"""<article class="product-card">
  <div class="skill-head">
    <span class="skill-id">{esc(p["kind"])}</span>
  </div>
  <h3>{esc(p["name"])}</h3>
  <p class="skill-author">主理人：{esc(p["owner"])}</p>
  <p class="skill-desc">{esc(p["summary"])}</p>
  <div class="card-actions">
    <a class="link-chip" href="{esc(p["url"])}" target="_blank" rel="noopener noreferrer">访问主页 ↗</a>
  </div>
</article>"""
        )
    return "\n".join(out)


def render_kit(share_kit):
    boost_li = "".join(
        f'<li><strong>{esc(b["channel"])}</strong>：{esc(b["support"])}（{esc(b["note"])}）</li>'
        for b in share_kit["boost_rules"]
    )
    spots_li = "".join(f"<li>{esc(sp)}</li>" for sp in share_kit["photo_spots"])
    return f"""<article class="kit-card">
  <h3>必带话题与一键入口</h3>
  <div class="hashtag-box">
    <span>{esc(share_kit["hashtags"])}</span>
    <button type="button" class="copy-chip" data-copy="{esc(share_kit["hashtags"])}" data-copy-label="活动话题标签">复制话题</button>
  </div>
  <div class="card-actions">
    <a class="link-chip" href="{esc(share_kit["official_guide"])}" target="_blank" rel="noopener noreferrer">官方参会指南 ↗</a>
    <a class="link-chip" href="{esc(share_kit["photo_album"])}" target="_blank" rel="noopener noreferrer">喔图高清云相册 ↗</a>
  </div>
</article>
<article class="kit-card">
  <h3>官方分发流量激励速览</h3>
  <ul class="kit-list">{boost_li}</ul>
</article>
<article class="kit-card">
  <h3>现场联名拍照打卡点</h3>
  <ul class="kit-list">{spots_li}</ul>
</article>"""


def render_gallery(photos):
    out = []
    for idx, p in enumerate(photos):
        out.append(
            f"""<figure class="photo-card">
  <button type="button" class="photo-trigger" data-photo-idx="{idx}" data-full-src="{esc(p["file"])}" data-title="{esc(p["title"])}" data-caption="{esc(p["caption"])}" aria-label="放大查看：{esc(p["title"])}">
    <img src="{esc(p["file"])}" alt="{esc(p["title"])}" loading="lazy" decoding="async">
    <span class="photo-tag">{esc(p["tag"])}</span>
  </button>
  <figcaption class="photo-meta">
    <strong>{esc(p["title"])}</strong>
    <span>{esc(p["caption"])}</span>
  </figcaption>
</figure>"""
        )
    out.append(
        """<article class="photo-card photo-card-cta">
  <a class="photo-trigger" href="https://m.alltuu.com/album/9fd2d35baaebb64affd5345c80ef92b9/?from=qrCode&amp;menu=live" target="_blank" rel="noopener noreferrer" aria-label="前往喔图查看完整现场照片直播">
    <img src="assets/photos/alltuu_cover.png" alt="1228 豆包工作邀你灵感开麦 · 喔图照片直播封面" loading="lazy" decoding="async">
    <span class="photo-tag">实时云相册 ↗</span>
  </a>
  <div class="photo-meta">
    <strong>喔图现场照片直播（持续更新）</strong>
    <span>摄影摄像全程跟拍中，点击直达完整云相册查看圆桌、开放麦与 12 组 Demo 原片。</span>
  </div>
</article>"""
    )
    return "\n".join(out)


def render_timeline(timeline):
    return "\n".join(
        f"""<article class="tl-item">
  <div class="tl-meta">
    <span class="tl-time">{esc(t["time"])}</span>
    <span class="tl-tag">{esc(t["tag"])}</span>
  </div>
  <h3>{esc(t["phase"])}</h3>
  <p>{esc(t["desc"])}</p>
</article>"""
        for t in timeline
    )


def render_recap_roundtable(items):
    return "\n".join(
        f"""<article class="recap-card">
  <div class="recap-card-head">
    <strong>{esc(x["speaker"])}</strong>
    <span class="recap-tagline">{esc(x["tagline"])}</span>
  </div>
  <p class="recap-desc">{esc(x["point"])}</p>
  <blockquote class="recap-quote">「{esc(x["quote"])}」</blockquote>
</article>"""
        for x in items
    )


def render_recap_openmic(items):
    return "\n".join(
        f"""<article class="openmic-card">
  <div class="openmic-top">
    <span class="skill-id">开放麦 #{esc(x["index"])}</span>
    <span class="openmic-metric">{esc(x["metric"])}</span>
  </div>
  <h4>{esc(x["title"])}</h4>
  <p class="skill-author">讲者：{esc(x["speaker"])}</p>
  <p class="recap-desc">{esc(x["summary"])}</p>
</article>"""
        for x in items
    )


def render_recap_insights(items):
    return "\n".join(
        f"""<article class="insight-item">
  <span class="insight-num">{esc(x["num"])}</span>
  <div>
    <strong>{esc(x["title"])}</strong>
    <p>{esc(x["desc"])}</p>
  </div>
</article>"""
        for x in items
    )


def render_featured_demo(featured):
    if not featured:
        return ""
    chips = "".join(f'<span class="platform-chip">{esc(h)}</span>' for h in featured.get("highlights", []))
    actions = []
    if featured.get("url"):
        actions.append(
            f'<a class="btn btn-primary btn-sm" href="{esc(featured["url"])}" target="_blank" rel="noopener noreferrer">在线试玩一等奖 ↗</a>'
        )
    if featured.get("repo_url"):
        actions.append(
            f'<a class="btn btn-secondary btn-sm" href="{esc(featured["repo_url"])}" target="_blank" rel="noopener noreferrer">GitHub 源码 ↗</a>'
        )
    qr_html = ""
    if featured.get("qr_image"):
        qr_html = f"""<div class="featured-demo-qr">
    <img src="{esc(featured["qr_image"])}" alt="扫码试玩一等奖《一织到底》" width="112" height="112" loading="lazy" decoding="async">
    <span>微信扫码即玩</span>
  </div>"""
    return f"""<article class="featured-demo">
  <div class="featured-demo-media">
    <img src="{esc(featured["image"])}" alt="{esc(featured["title"])}" loading="lazy" decoding="async">
  </div>
  <div class="featured-demo-body">
    <span class="rt-badge">{esc(featured["badge"])}</span>
    <h4>{esc(featured["title"])}</h4>
    <p class="featured-demo-sub">{esc(featured["subtitle"])}</p>
    <p>{esc(featured["summary"])}</p>
    <div class="card-platforms">{chips}</div>
    <div class="featured-demo-actions">{"".join(actions)}</div>
  </div>
  {qr_html}
</article>"""


def render_demos(slots):
    out = []
    for d in slots:
        status = d.get("status", "live-pending")
        is_winner = status.startswith("winner-")
        extra_cls = f" demo-slot-{status}" if is_winner else (" demo-slot-team" if status == "presented" else "")
        award_txt = d.get("award") or ("已拉票" if status == "announced" else "待收录")
        pill_cls = "demo-pill demo-pill-live" if is_winner else "demo-pill"
        play_btn = ""
        if d.get("url"):
            play_btn = f'<div class="demo-slot-actions"><a class="link-chip" href="{esc(d["url"])}" target="_blank" rel="noopener noreferrer">在线试玩 Demo ↗</a></div>'
        out.append(
            f"""<article class="demo-slot{extra_cls}">
  <div class="demo-slot-top">
    <span class="demo-slot-id">{esc(d["id"])} · {esc(d["team"])}</span>
    <span class="{pill_cls}">{esc(award_txt)}</span>
  </div>
  <strong>{esc(d["title"])}</strong>
  <div class="demo-slot-members">{esc(d["members"])}</div>
  <p>{esc(d["summary"])}</p>
  {play_btn}
</article>"""
        )
    return "\n".join(out)


def build_svg_platforms(creators):
    counts = Counter()
    for c in creators:
        for p in c.get("platform_keys", []):
            counts[p] += 1
    ordered = [
        ("微信公众号", "#2563EB"),
        ("小红书", "#E11D48"),
        ("GitHub", "#0F172A"),
        ("即刻", "#D97706"),
        ("X", "#334155"),
        ("抖音", "#0284C7"),
        ("B站", "#EC4899"),
        ("观猹", "#7C3AED"),
        ("播客", "#059669"),
        ("Bonjour", "#EA580C"),
    ]
    rows = sorted(
        [(label, counts[label], color) for label, color in ordered if counts[label] > 0],
        key=lambda x: (-x[1], x[0]),
    )
    max_val = max(v for _, v, _ in rows) if rows else 1
    height = 36 + len(rows) * 32 + 20
    bars = []
    for i, (label, val, color) in enumerate(rows):
        y = 30 + i * 32
        bar_w = int((val / max_val) * 310)
        bars.append(
            f'<text x="96" y="{y + 15}" text-anchor="end" font-size="12.5" font-weight="600" fill="#1E293B">{esc(label)}</text>'
            f'<rect x="108" y="{y + 2}" width="310" height="18" rx="5" fill="#E2E8F0"/>'
            f'<rect x="108" y="{y + 2}" width="{bar_w}" height="18" rx="5" fill="{color}"/>'
            f'<text x="{108 + bar_w + 8}" y="{y + 15}" font-size="12" font-weight="700" fill="#0F172A">{val} 位</text>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 {height}" role="img" aria-label="{len(creators)}位已核验博主主阵地平台覆盖分布">
  <rect width="490" height="{height}" rx="8" fill="#FFFDF9"/>
  {"".join(bars)}
</svg>"""


def build_svg_roles(stats):
    items = [
        ("圆桌核心嘉宾（已核验）", stats["roundtable_guests"], "#D97706"),
        ("其他参会博主/投资人（已核验）", stats["verified_creators"], "#2563EB"),
        ("参会成员（公开主号待补录）", stats["pending_onsite"], "#64748B"),
        ("主办方 / 现场执行工作人员", stats["organizers_staff"], "#059669"),
        ("角色待确认（fafa）", stats["role_unconfirmed"], "#94A3B8"),
    ]
    total = stats["unique_people"]
    height = 36 + len(items) * 52 + 24
    rows = []
    for i, (label, val, color) in enumerate(items):
        y = 28 + i * 52
        pct = round(val * 100 / total)
        bar_w = max(8, int((val / total) * 450))
        rows.append(
            f'<text x="20" y="{y + 12}" font-size="12.5" font-weight="600" fill="#1E293B">{esc(label)}</text>'
            f'<text x="470" y="{y + 12}" text-anchor="end" font-size="12" font-weight="700" fill="#0F172A">{val} 人（{pct}%）</text>'
            f'<rect x="20" y="{y + 20}" width="450" height="14" rx="7" fill="#E2E8F0"/>'
            f'<rect x="20" y="{y + 20}" width="{bar_w}" height="14" rx="7" fill="{color}"/>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 {height}" role="img" aria-label="全群{total}位成员角色与核验结构">
  <rect width="490" height="{height}" rx="8" fill="#FFFDF9"/>
  {"".join(rows)}
</svg>"""


def main():
    creators_data = json.loads((DATA / "creators.json").read_text("utf-8"))
    skills_data = json.loads((DATA / "skills.json").read_text("utf-8"))
    schedule_data = json.loads((DATA / "schedule.json").read_text("utf-8"))
    demos_data = json.loads((DATA / "demos.json").read_text("utf-8"))
    photos_data = json.loads((DATA / "photos.json").read_text("utf-8"))
    recap_data = json.loads((DATA / "recap.json").read_text("utf-8"))

    template = (SRC / "template.html").read_text("utf-8")
    creators = creators_data["creators"]

    replacements = {
        "<!--BUILD:ROUNDTABLE_SSR-->": render_roundtable(creators),
        "<!--BUILD:RECAP_ROUNDTABLE_SSR-->": render_recap_roundtable(recap_data["roundtable"]),
        "<!--BUILD:RECAP_OPENMIC_SSR-->": render_recap_openmic(recap_data["open_mic"]),
        "<!--BUILD:RECAP_INSIGHTS_SSR-->": render_recap_insights(recap_data["insights"]),
        "<!--BUILD:CREATORS_SSR-->": render_creators(creators),
        "<!--BUILD:PENDING_SSR-->": render_pending(creators_data["pending_onsite"]),
        "<!--BUILD:ORGANIZERS_SSR-->": render_organizers(creators_data["organizers"]),
        "<!--BUILD:SKILLS_SSR-->": render_skills(skills_data["skills"]),
        "<!--BUILD:PRODUCTS_SSR-->": render_products(skills_data["products"]),
        "<!--BUILD:SVG_PLATFORMS-->": build_svg_platforms(creators),
        "<!--BUILD:SVG_ROLES-->": build_svg_roles(creators_data["event"]["stats"]),
        "<!--BUILD:KIT_SSR-->": render_kit(schedule_data["share_kit"]),
        "<!--BUILD:GALLERY_SSR-->": render_gallery(photos_data["photos"]),
        "<!--BUILD:TIMELINE_SSR-->": render_timeline(schedule_data["timeline"]),
        "<!--BUILD:FEATURED_DEMO_SSR-->": render_featured_demo(demos_data.get("featured_demo")),
        "<!--BUILD:DEMOS_SSR-->": render_demos(demos_data["slots"]),
    }

    rendered = template
    for marker, fragment in replacements.items():
        if marker not in rendered:
            raise RuntimeError(f"Missing template marker: {marker}")
        rendered = rendered.replace(marker, fragment)

    (ROOT / "index.html").write_text(rendered, "utf-8")
    shutil.copy2(SRC / "styles.css", ROOT / "styles.css")
    shutil.copy2(SRC / "app.js", ROOT / "app.js")

    bundle = {
        "event": creators_data["event"],
        "creators": creators,
        "skills": skills_data["skills"],
        "products": skills_data["products"],
    }
    (ROOT / "data.js").write_text(
        "window.DOUBAO_MCD_DATA = " + json.dumps(bundle, ensure_ascii=False, indent=2) + ";\n",
        "utf-8",
    )
    print(f"Built index.html ({len(rendered):,} bytes), styles.css, app.js, data.js")


if __name__ == "__main__":
    main()
