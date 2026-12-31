"""
Vercel serverless entry point.

Vercel ka Python runtime api/ folder ki har file ko ek serverless
function banata hai. FastAPI app ASGI hai — Vercel use seedha chala
leta hai, bas `app` naam se export karna hai.
vercel.json saare paths yahi bhejta hai, isliye website, /samples,
/ask sab ek hi function se chalte hain.
"""

import sys
from pathlib import Path

# app.py aur rag.py project root me hain, api/ ke ek level upar.
# Root ko sys.path me daalo taaki import mile, chahe Vercel function
# kisi bhi working directory se chale.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app  # noqa: E402,F401  (Vercel yahi `app` uthata hai)
