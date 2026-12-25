"""Lịch bắn pháo hoa dùng chung cho hình và tiếng. Toạ độ theo bề ngang khung hình (0..1), y từ trên xuống, tính theo 16:9."""
import random
MAU=["vang","do","xanh","tim","luc","bac"]; KIEU=["cuc","lieu","vong","doi_mau"]
def lich(dai,hat=2027):
    """[(t_ban, t_no, x, y, co, mau, kieu)], t tính từ đúng 0:00. dai: số giây có pháo."""
    r=random.Random(hat); L=[]
    def ban(tn,x,y,co,m,k): L.append((round(tn-r.uniform(.9,1.3),3),round(tn,3),round(x,3),round(y,3),round(co,3),m,k))
    for i,x in enumerate((.50,.30,.68,.42,.58)): ban(.15+.28*i,x,.16+.05*(i%2),.17-.02*(i%3),MAU[i],KIEU[i%4])      # loạt mở màn
    ngang=lambda:r.uniform(.08,.60) if r.random()<.74 else r.uniform(.80,.95)      # chừa tháp đồng hồ
    t=2.2
    while t<dai-9: ban(t,ngang(),r.uniform(.08,.30),r.uniform(.07,.17),r.choice(MAU),r.choice(KIEU)); t+=r.uniform(.30,.85)
    while t<dai-3: ban(t,ngang(),r.uniform(.07,.28),r.uniform(.10,.19),r.choice(MAU),r.choice(KIEU)); t+=r.uniform(.16,.40)      # chùm kết
    return sorted(L,key=lambda q:q[1])
