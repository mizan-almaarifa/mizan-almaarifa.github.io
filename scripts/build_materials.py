#!/usr/bin/env python3
"""يبني ملف materials.js من محتوى مجلد files.

الترتيب: files/<الصف>/<المادة>/<اسم الملف>
- العنوان: اسم الملف دون الامتداد
- النوع: من كلمة في اسم الملف (ملخص، ورقة عمل...) وإلا "درس"
- الحجم والتاريخ: يُحسبان تلقائيًا (التاريخ من أول رفع للملف)
"""
import json, os, subprocess, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, "files")

# الترتيب مهم: الأدق أولًا
TYPE_WORDS = [
    ("امتحان رسمي", ["امتحان رسمي", "الامتحان الرسمي", "امتحانات رسمية", "الامتحانات الرسمية", "دورة رسمية", "الدورة الرسمية"]),
    ("خطة درس", ["خطة درس", "خطة الدرس", "تحضير"]),
    ("ورقة عمل", ["ورقة عمل", "أوراق عمل", "اوراق عمل"]),
    ("ملخص", ["ملخص", "تلخيص", "خلاصة"]),
    ("اختبار", ["اختبار", "امتحان", "مسابقة", "فرض"]),
    ("نشاط", ["نشاط", "أنشطة", "انشطة", "تمارين", "تمرين"]),
]

def kind(name):
    for t, words in TYPE_WORDS:
        if any(w in name for w in words):
            return t
    return "درس"

def human(n):
    return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{max(1, round(n / 1024))} KB"

def added(path):
    try:
        out = subprocess.run(["git", "log", "--follow", "--diff-filter=A", "--format=%cs", "--", path],
                             cwd=ROOT, capture_output=True, text=True).stdout.split()
        if out:
            return out[-1]
    except Exception:
        pass
    return datetime.date.today().isoformat()

items = []
for dirpath, _, names in os.walk(FILES):
    rel = os.path.relpath(dirpath, FILES).split(os.sep)
    if len(rel) < 2 or rel[0] == ".":
        continue
    grade, subject = rel[0], rel[1]
    for n in names:
        if n.startswith("."):
            continue
        p = os.path.join(dirpath, n)
        relpath = os.path.relpath(p, ROOT).replace(os.sep, "/")
        title = os.path.splitext(n)[0].replace("_", " ").strip()
        items.append({"title": title, "subject": subject, "grade": grade, "type": kind(title),
                      "file": relpath, "size": human(os.path.getsize(p)), "date": added(relpath)})

items.sort(key=lambda m: (m["date"], m["title"]), reverse=True)
with open(os.path.join(ROOT, "materials.js"), "w", encoding="utf-8") as f:
    f.write("// هذا الملف يُبنى تلقائيًا من مجلد files، لا تعدّله يدويًا\n")
    f.write("window.MATERIALS = " + json.dumps(items, ensure_ascii=False, indent=1) + ";\n")
print(f"{len(items)} ملف")
