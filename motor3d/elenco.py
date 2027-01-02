from gerar import pessoa
import sys
def h(c): # sRGB hex -> linear
    c=[int(c[i:i+2],16)/255 for i in(1,3,5)]; return [((x+.055)/1.055)**2.4 if x>.04 else x/12.92 for x in c]
OM={'caucasian':.6,'african':.2,'asian':.2}
E=dict(
 jesus=dict(gen='male',idade={'young':.88,'old':.12},raca=OM,pele=h('#D3A07C'),labio=h('#A85F50'),cabelo=h('#3E2617'),iris='#6B4526',tunica=h('#EFE7D6'),faixa=h('#3468A8'),diagonal=True,saia=1.4,
   estilo='longo',compr=2.75,passos=14,onda=1.6,fios=4600,largura=.064,barba=1.0,gola=.88,linha=.60,soby=.02,sob=520,extra={'head/head-oval':.5,'mouth/mouth-angles-up':.35,'LR:cheek/cheek-volume-decr':.2,'LR:eyes/eye-scale-incr':.35}),
 menina=dict(gen='female',idade={'baby':.36,'child':.64},raca=OM,pele=h('#D9A27C'),labio=h('#C4705F'),cabelo=h('#2F1B10'),iris='#5A3A1E',tunica=h('#D9788C'),faixa=h('#F3E3C0'),laco=h('#E8C24A'),
   estilo='preso',compr=1.35,passos=10,fios=4200,largura=.06,vol=.45,tranca=True,sob=330,sobl=.6,manga=.7,gola=.62,barra=.75,blush=.75,linha=.60,extra={'LR:eyes/eye-scale-incr':.7,'head/head-round':.4,'LR:cheek/cheek-volume-incr':.35,'mouth/mouth-angles-up':.4,'mouth/mouth-scale-horiz-incr':.55,'mouth/mouth-lowerlip-volume-decr':.6,'mouth/mouth-upperlip-volume-decr':.5,'nose/nose-scale-horiz-decr':.4}),
 menino=dict(gen='male',idade={'baby':.40,'child':.60},raca=OM,pele=h('#C08C66'),labio=h('#A85D4E'),cabelo=h('#1F140D'),iris='#4A2E18',tunica=h('#5E93B8'),faixa=h('#7A4B2A'),
   estilo='curto',compr=.5,passos=7,fios=5200,largura=.056,onda=1.2,vol=1.0,franja=.9,sob=380,manga=.7,gola=.62,barra=.9,blush=.6,linha=.56,extra={'LR:eyes/eye-scale-incr':.6,'head/head-round':.3,'LR:cheek/cheek-volume-incr':.25,'mouth/mouth-angles-up':.4,'mouth/mouth-scale-horiz-incr':.55,'mouth/mouth-lowerlip-volume-decr':.6,'mouth/mouth-upperlip-volume-decr':.5}))

B_=dict(raca=OM,gola=.80,linha=.60,sob=420)
E['zaqueu']=dict(B_,gen='male',idade={'young':.62,'old':.38},peso='maxweight',pele=h('#CF9870'),labio=h('#A65B4C'),cabelo=h('#2A1A11'),iris='#5B3A1C',tunica=h('#7E3B8C'),faixa=h('#D9A93A'),saia=1.75,
   estilo='curto',compr=.45,passos=7,fios=3600,largura=.06,onda=1,vol=.7,franja=.5,barba=.62,nbarba=5200,blush=.8,extra={'head/head-round':.75,'LR:cheek/cheek-volume-incr':.5,'LR:eyes/eye-scale-incr':.65,'mouth/mouth-angles-up':.35,'nose/nose-scale-horiz-incr':.35,'nose/nose-volume-incr':.35})
E['homem']=dict(B_,gen='male',idade={'young':.8,'old':.2},pele=h('#B9835C'),labio=h('#96564A'),cabelo=h('#19110C'),iris='#3E2715',tunica=h('#7C8A4A'),faixa=h('#6B4226'),saia=1.4,
   estilo='curto',compr=.55,passos=7,fios=4200,largura=.06,onda=1.6,vol=1,franja=.7,barba=.8,extra={'head/head-square':.45,'LR:eyes/eye-scale-incr':.35,'nose/nose-scale-vert-incr':.3})
E['mulher']=dict(B_,gen='female',idade={'young':1.0},pele=h('#CF9C78'),labio=h('#B4574E'),cabelo=h('#2B1A12'),iris='#54351B',tunica=h('#2F8C86'),faixa=h('#E2C48A'),saia=1.35,
   estilo='longo',compr=2.9,passos=14,onda=2,fios=4200,largura=.066,sobl=.7,blush=.7,extra={'head/head-oval':.6,'LR:eyes/eye-scale-incr':.6,'mouth/mouth-angles-up':.3})
E['velho']=dict(B_,gen='male',idade={'young':.25,'old':.75},pele=h('#C99A78'),labio=h('#A06A5C'),cabelo=h('#CFC8BC'),iris='#4C3A28',tunica=h('#A89272'),faixa=h('#5B4636'),saia=1.4,
   estilo='curto',compr=.55,passos=7,fios=3800,largura=.06,onda=1,vol=.8,franja=.3,linha=.72,barba=1.5,extra={'head/head-oval':.4,'LR:eyes/eye-scale-incr':.3})
E['pedro']=dict(B_,gen='male',idade={'young':.45,'old':.55},peso='maxweight',pele=h('#BE8A62'),labio=h('#9A5A4A'),cabelo=h('#4A3A2E'),iris='#4A3018',tunica=h('#9A5528'),faixa=h('#2F5A3C'),saia=1.4,
   estilo='curto',compr=.6,passos=7,fios=4200,largura=.06,onda=2.2,vol=1.1,franja=.4,linha=.66,barba=1.6,extra={'head/head-square':.35,'LR:eyes/eye-scale-incr':.35,'nose/nose-scale-horiz-incr':.3,'nose/nose-volume-incr':.25,'mouth/mouth-angles-up':.25})
E['joao']=dict(B_,gen='male',idade={'young':1.0},peso='minweight',pele=h('#CC9670'),labio=h('#A65E4E'),cabelo=h('#2A170C'),iris='#5A3A1C',tunica=h('#3F7F5A'),faixa=h('#D2A848'),saia=1.4,
   estilo='longo',compr=1.5,passos=10,onda=1.4,fios=4200,largura=.062,vol=.9,franja=.6,barba=.25,nbarba=2500,blush=.6,extra={'head/head-oval':.5,'LR:eyes/eye-scale-incr':.55,'mouth/mouth-angles-up':.35})
E['maria']=dict(B_,gen='female',idade={'young':.55,'old':.45},pele=h('#CF9C78'),labio=h('#A85A50'),cabelo=h('#3A2416'),iris='#54351B',tunica=h('#2E5D9E'),faixa=h('#EDE3CC'),saia=1.35,
   estilo='longo',compr=2.6,passos=14,onda=1.5,fios=4200,largura=.066,sobl=.7,blush=.55,extra={'head/head-oval':.6,'LR:eyes/eye-scale-incr':.45,'mouth/mouth-angles-up':.35})
E['egipcio']=dict(B_,gen='male',idade={'young':.5,'old':.5},pele=h('#A8714C'),labio=h('#8A4E40'),cabelo=h('#15100C'),iris='#3A2514',tunica=h('#E8DCC0'),faixa=h('#C2662E'),saia=1.4,
   estilo='curto',compr=.4,passos=7,fios=3000,largura=.06,onda=1,vol=.6,franja=.2,barba=.5,nbarba=4000,extra={'head/head-oval':.4,'LR:eyes/eye-scale-incr':.35,'mouth/mouth-angles-up':.3})
E['coxo']=dict(B_,gen='male',idade={'young':.62,'old':.38},peso='minweight',pele=h('#B07A55'),labio=h('#8E5246'),cabelo=h('#2B1E15'),iris='#3E2A18',tunica=h('#A39276'),faixa=h('#5E4A36'),saia=1.4,
   estilo='longo',compr=1.1,passos=9,onda=2.4,fios=4000,largura=.064,vol=1.15,franja=.8,linha=.62,barba=1.25,extra={'head/head-oval':.5,'LR:eyes/eye-scale-incr':.45,'LR:cheek/cheek-volume-decr':.45,'nose/nose-scale-vert-incr':.25})
E['saulo']=dict(B_,gen='male',idade={'young':.78,'old':.22},pele=h('#C28B63'),labio=h('#9C5A4A'),cabelo=h('#1E130C'),iris='#3E2715',tunica=h('#8E2C2C'),faixa=h('#2B3550'),saia=1.4,
   estilo='curto',compr=.5,passos=7,fios=4400,largura=.06,onda=2.0,vol=1.0,franja=.5,barba=.9,extra={'head/head-oval':.35,'LR:eyes/eye-scale-incr':.4,'nose/nose-scale-vert-incr':.35,'nose/nose-volume-incr':.2})
E['ananias']=dict(B_,gen='male',idade={'young':.35,'old':.65},pele=h('#C69572'),labio=h('#9E6556'),cabelo=h('#BDB6AA'),iris='#4C3A28',tunica=h('#2F558C'),faixa=h('#E6D8B6'),saia=1.4,
   estilo='longo',compr=1.2,passos=9,onda=1.6,fios=4000,largura=.064,vol=.9,franja=.2,linha=.70,barba=1.7,extra={'head/head-oval':.5,'LR:eyes/eye-scale-incr':.4,'mouth/mouth-angles-up':.35})
E['silas']=dict(B_,gen='male',idade={'young':.9,'old':.1},pele=h('#C9946C'),labio=h('#A0604E'),cabelo=h('#5A3A22'),iris='#5A3A1C',tunica=h('#C08A2E'),faixa=h('#6E2E1E'),saia=1.4,
   estilo='curto',compr=.75,passos=8,fios=4400,largura=.06,onda=2.6,vol=1.2,franja=.8,barba=.55,nbarba=4200,blush=.6,extra={'head/head-round':.3,'LR:eyes/eye-scale-incr':.5,'mouth/mouth-angles-up':.45,'nose/nose-scale-horiz-decr':.2})
E['carcereiro']=dict(B_,gen='male',idade={'young':.55,'old':.45},peso='maxweight',pele=h('#B07B54'),labio=h('#8E5244'),cabelo=h('#16100B'),iris='#3A2412',tunica=h('#4E4A44'),faixa=h('#7A4A26'),saia=1.4,
   estilo='curto',compr=.3,passos=6,fios=3200,largura=.06,onda=1,vol=.5,franja=.1,linha=.66,barba=1.3,extra={'head/head-square':.65,'LR:eyes/eye-scale-incr':.25,'nose/nose-scale-horiz-incr':.35,'nose/nose-volume-incr':.3,'LR:cheek/cheek-volume-incr':.3})
E['viuva']=dict(B_,gen='female',idade={'young':.3,'old':.7},peso='minweight',pele=h('#C08A66'),labio=h('#9C6A5C'),cabelo=h('#7A6E64'),iris='#4C3420',tunica=h('#6A5A4A'),faixa=h('#3E3226'),saia=1.35,
   estilo='preso',compr=1.0,passos=10,fios=3600,largura=.06,vol=.5,sobl=.7,blush=.35,linha=.70,extra={'head/head-oval':.6,'LR:eyes/eye-scale-incr':.45,'LR:cheek/cheek-volume-decr':.35,'mouth/mouth-angles-up':.25})
E['rico']=dict(B_,gen='male',idade={'young':.45,'old':.55},peso='maxweight',pele=h('#C99068'),labio=h('#9E5C4C'),cabelo=h('#22160E'),iris='#3E2715',tunica=h('#25508F'),faixa=h('#D9A93A'),saia=1.5,diagonal=True,
   estilo='curto',compr=.5,passos=7,fios=3800,largura=.06,onda=1.4,vol=.9,franja=.3,linha=.64,barba=1.5,extra={'head/head-square':.3,'LR:eyes/eye-scale-incr':.3,'nose/nose-scale-vert-incr':.35,'nose/nose-volume-incr':.3,'LR:cheek/cheek-volume-incr':.35})
E['adao']=dict(B_,gen='male',idade={'young':.92,'old':.08},pele=h('#C48D64'),labio=h('#A05E4C'),cabelo=h('#3A2414'),iris='#4A2E16',tunica=h('#D8C7A0'),faixa=h('#5E7A34'),saia=1.4,
   estilo='curto',compr=.8,passos=8,fios=4600,largura=.06,onda=2.4,vol=1.2,franja=.6,barba=.7,nbarba=4600,blush=.5,extra={'head/head-oval':.4,'LR:eyes/eye-scale-incr':.45,'mouth/mouth-angles-up':.4})
E['eva']=dict(B_,gen='female',idade={'young':1.0},pele=h('#CF9C78'),labio=h('#B85A50'),cabelo=h('#4A2A16'),iris='#5A3A1C',tunica=h('#E9DDBE'),faixa=h('#C9506A'),saia=1.35,
   estilo='longo',compr=3.1,passos=14,onda=2.6,fios=4600,largura=.066,sobl=.7,blush=.75,extra={'head/head-oval':.6,'LR:eyes/eye-scale-incr':.65,'mouth/mouth-angles-up':.45})
E['noe']=dict(B_,gen='male',idade={'young':.3,'old':.7},peso='maxweight',pele=h('#C08A62'),labio=h('#9A5E50'),cabelo=h('#E4DED2'),iris='#4A3420',tunica=h('#8A4A2A'),faixa=h('#E2CFA0'),saia=1.4,
   estilo='longo',compr=1.3,passos=9,onda=1.8,fios=4200,largura=.064,vol=1.0,franja=.15,linha=.70,barba=2.1,extra={'head/head-oval':.4,'LR:eyes/eye-scale-incr':.45,'mouth/mouth-angles-up':.4,'nose/nose-volume-incr':.25})
E['esposa']=dict(B_,gen='female',idade={'young':.45,'old':.55},pele=h('#C89370'),labio=h('#A8605A'),cabelo=h('#8E8478'),iris='#4C3420',tunica=h('#7A2E3E'),faixa=h('#E6C27A'),saia=1.35,
   estilo='preso',compr=1.1,passos=10,fios=3800,largura=.06,vol=.55,sobl=.7,blush=.5,linha=.68,extra={'head/head-oval':.5,'LR:eyes/eye-scale-incr':.5,'mouth/mouth-angles-up':.35})
E['chefe']=dict(B_,gen='male',idade={'young':.6,'old':.4},peso='maxweight',pele=h('#C48C62'),labio=h('#9A584A'),cabelo=h('#120C08'),iris='#3A2412',tunica=h('#6E1F3A'),faixa=h('#D9A93A'),saia=1.5,diagonal=True,
   estilo='curto',compr=.55,passos=7,fios=4000,largura=.06,onda=2.0,vol=1.0,franja=.2,linha=.64,barba=1.35,extra={'head/head-square':.45,'LR:eyes/eye-scale-incr':.35,'nose/nose-scale-vert-incr':.3,'nose/nose-volume-incr':.3,'mouth/mouth-angles-up':.2})
def leve(o,**k): 
    o=dict(o); o.update(lod=1,fios=950,largura=.15,passos=8 if o['estilo']=='longo' else 6,nbarba=900,lbarba=.065,sbarba=4,sob=90); o['sobl']=o.get('sobl',1)*1.2; o.update(k); return o
for n in list(E): E[n+'_l']=leve(E[n])
E['menina_l'].update(estilo='preso'); 
for n in (sys.argv[1:] or E): pessoa(n,E[n])
