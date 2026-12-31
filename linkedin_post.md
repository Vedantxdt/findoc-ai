# LinkedIn post draft — FinDoc AI

Post karne se pehle: live link aur GitHub link bharna hai (neeche placeholder).
Screenshot 3 lagege: `screenshots/01-home.png`, `02-chat-proof.png`, `03-compare.png`
(ya `demo.mp4` video). Numbers eval report se hain, sample documents par.

---

CA firm me internship ke time ek cheez baar baar dekhi. Notice ya report
padhne me ghante jate hain, aur ek number galat padho to pura kaam bigad
jata hai.

Isi liye FinDoc AI banaya. Annual report, GST notice ya TDS circular
upload karo, Hindi ya English me sawaal poochho. Jawab document se aata
hai, page number ke proof ke saath. Document me jawab nahi hai to system
saaf bolta hai nahi mila. Guess kabhi nahi karta, kyunki finance me galat
number, jawab na milne se zyada khatarnak hai.

Do saal ki report compare bhi hoti hai. Revenue, profit, karz, har number
side by side, percent farak ke saath, aur har number ke peeche page ka
proof. Percent wala hisaab code karta hai, AI nahi.

50 sawaalo par test kiya. English, Hindi, Hinglish, compare, aur 10 aise
sawaal jinka jawab document me tha hi nahi. 50 ke 50 sahi, aur 10 ke 10
galat sawaal sahi tareeke se roke. Ye test chhote sample documents par
hai, asli badi report par score kam hoga, ye baat chhupana nahi hai.

Stack: Python, FastAPI, TF-IDF search, bina API key ke chalta hai.

Try karo: [LIVE LINK YAHAN]
Code: [GITHUB LINK YAHAN]

#Python #FastAPI #RAG #DataAnalytics #BuildInPublic

---

## Resume bullet

Built FinDoc AI, a RAG-based finance document assistant (FastAPI, TF-IDF)
that answers Hindi/English questions from annual reports and GST/TDS
documents with page-level citations and a don't-know guard; 50/50 on a
labelled eval set including 10/10 correct refusals, ~4 ms average response
(sample documents).

## Interview me agar poochhe "100% kaise?"

Bolna: test set chhota hai, 3-page sample documents hain, isliye score
uncha hai. Asli kaam guard ka hai — jawab ke saath proof, aur document me
nahi hai to mana. Badi report par chunking aur search aur behtar karna
padega, wo agla step hai.
