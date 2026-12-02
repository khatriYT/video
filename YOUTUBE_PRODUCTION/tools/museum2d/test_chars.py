import sys, time
from gfx import Canvas, Light
from rig import person
t=time.time()
cv=Canvas(seed=1)
cv.vgrad([(0,"#20304F"),(1,"#5A6E9A")])
L=Light(key_dir=(-0.7,-0.7), key_col="#FFC98A", shadow_col="#2E3F78", rim_dir=(0.8,-0.2), rim_col="#8FE0FF")
person(cv,L,230,900,1.0,"hero",expr="neutral",pose=dict(armR=(40,40),look=(1,0)))
person(cv,L,560,900,1.0,"hero",expr="fear",armour=True,sweat=True,pose=dict(armL=(-30,-60),armR=(30,60)))
person(cv,L,900,900,1.0,"okafor",expr="determined",pose=dict(lean=-4,legR=(14,4)))
person(cv,L,1180,900,0.8,"priya",expr="relief")
person(cv,L,1480,900,1.0,"zombie",outfit="#6B5A72",pose=dict(lean=10,armL=(100,-8),armR=(112,6),head=10))
person(cv,L,1760,900,1.0,"hero",expr="exhausted",armour="full",sweat=True,pose=dict(lean=18,head=10,armL=(30,20),armR=(-10,30)))
cv.finish().save(sys.argv[1]); print(round(time.time()-t,1),'s')
