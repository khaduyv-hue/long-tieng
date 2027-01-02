# Lịch thoại tập 1. MOC: giây bắt đầu 8 cảnh và giây kết thúc. THOAI: (cảnh, ai, bắt đầu, dài, câu; "|" là xuống dòng)
MOC=[0,6,14,22,29,35,47,53,60]
_CO=[("Next, please!",.8,1.0),("What can I get you?",.9,1.3),("What size?",.9,1.0),("Regular milk|or oat milk?",1.0,1.9),
     ("Anything else?",1.6,1.1),("Sorry, your card|was declined.",2.0,2.2),("Can I get your name?",.5,1.4),("Latte for Wax!",1.6,1.4)]
# (câu, chỗ cắt trong anh.mp3: đầu, cuối, giây bắt đầu trong cảnh)
_ANH=[("Oh, sorry!",0.0,.78,2.6),("Can I get a latte,|please?",2.70,3.80,3.2),("Large, please.",5.60,6.55,3.4),("Oat milk, please.",8.38,9.40,4.1),
      ("And a muffin.",11.27,11.95,3.9),("Can I pay cash?",13.83,14.82,6.0),("It's Max.",16.70,17.52,2.5),("...Close enough.",19.62,20.66,5.2)]
THOAI=[(i,"co",MOC[i]+b,d,c) for i,(c,b,d) in enumerate(_CO)]+[(i,"anh",MOC[i]+t,b-a,c) for i,(c,a,b,t) in enumerate(_ANH)]
CAT_ANH=[(MOC[i]+t,a,b) for i,(c,a,b,t) in enumerate(_ANH)]
