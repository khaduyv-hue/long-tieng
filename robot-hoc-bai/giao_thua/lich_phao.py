"""Lịch bắn pháo hoa dùng chung cho hình và tiếng. Toạ độ theo bề ngang khung hình (0..1), y từ trên xuống, tính theo 16:9."""
import random
MAU=["vang","do","xanh","tim","luc","bac"]; KIEU=["cuc","lieu","vong","doi_mau"]
def lich(dai,hat=2027):
    """[(t_ban, t_no, x, y, co, mau, kieu)], t tính từ đúng 0:00. dai: số giây có pháo."""
    r=random.Random(hat); L=[]
    def ban(tn,x,y,co,m,k): L.append((round(tn-r.uniform(.9,1.3),3),round(tn,3),round(x,3),round(y,3),round(co,3),m,k))
    for i,x in enumerate((.50,.30,.68,.42,.58)): ban(.15+.28*i,x,.16+.05*(i%2),.17-.02*(i%3),MAU[i],KIEU[i%4])      # loạt mở màn
    t=2.4
    while t<dai-9: ban(t,r.uniform(.16,.86),r.uniform(.08,.30),r.uniform(.07,.17),r.choice(MAU),r.choice(KIEU)); t+=r.uniform(.45,1.25)
    while t<dai-3: ban(t,r.uniform(.16,.86),r.uniform(.07,.28),r.uniform(.10,.19),r.choice(MAU),r.choice(KIEU)); t+=r.uniform(.16,.40)      # chùm kết
    return sorted(L,key=lambda q:q[1])
