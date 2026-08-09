from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
from urllib.parse import quote
import requests, io, time

OUT=Path('generated'); OUT.mkdir(exist_ok=True)
CACHE=Path('.photo_cache'); CACHE.mkdir(exist_ok=True)
NAVY='#0B2B59'; GOLD='#C78B2A'; CREAM='#FBF8F1'; MUTED='#5F6B7A'; RED='#A93B36'; GREEN='#26634A'; WHITE='#FFFFFF'; PALE='#F7F1E7'
W=1800; HEADER=250; FOOTER=135; GAP=24
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def F(n,b=False): return ImageFont.truetype(BOLD if b else FONT,n)

def commons(fn,w=1600):
    return 'https://commons.wikimedia.org/wiki/Special:Redirect/file/'+quote(fn,safe='')+'?width='+str(w)

P={
'for_check':('Domestic Check-In Counters, Fortaleza Airport, 30-01-2026.jpg','Fortaleza Airport • check-in doméstico, 2026','Jcornelius • CC BY-SA 4.0'),
'for_ext':('FORTALEZA AIRPORT.jpg','Aeroporto de Fortaleza • terminal','Thais S Monteiro • CC BY-SA 4.0'),
'gig':('Área de embarque do aeroporto Galeão, Rio de Janeiro, maio de 2025 (3).jpg','RIOgaleão • área de embarque, 2025','Fronteira • CC BY-SA 4.0'),
'dxb1':('Dubai International Airport interior of Terminal 3, 2019, 01.jpg','Dubai International • Terminal 3','Kgbo • CC BY-SA 4.0'),
'dxb3':('Dubai International Airport interior of Terminal 3, 2019, 03.jpg','Dubai International • Terminal 3','Kgbo • CC BY-SA 4.0'),
'can_arr':('Intl & HK-MO-TW Arrivals, Terminal 3, Guangzhou Baiyun International Airport 20251221.jpg','Guangzhou Baiyun T3 • chegadas internacionais, 2025','Tim Wu • CC BY-SA 4.0'),
'can_dep':('Guangzhou Baiyun International Airport Terminal 3 departure deck 2025-12-13 (2).jpg','Guangzhou Baiyun T3 • partidas, 2025','Sun8908 • CC BY-SA 4.0'),
'fair':('Canton Fair Complex 20230630-07.jpg','Canton Fair Complex • Guangzhou','中少 • CC BY-SA 4.0'),
'fair_air':('Aerial View, Zone A & D, Canton Fair Complex 20230701.jpg','Canton Fair Complex • vista aérea','Tim Wu • CC BY-SA 4.0'),
'tower':('Huacheng Square and Canton Tower at night 1.jpg','Huacheng Square + Canton Tower à noite','そらみみ • CC BY-SA 4.0'),
'factory1':('Industrial production line operating in a large modern factory.jpg','Linha industrial real • referência técnica','Shixart1985 • CC BY 2.0'),
'factory2':('Mechanical equipment works on a production line in a factory.jpg','Máquinas em linha industrial real • referência','Shixart1985 • CC BY 2.0'),
'yiwu_view':('201706 Overview of Yiwu International Trading Town.jpg','Yiwu International Trade City • vista geral','MNXANL • CC BY-SA 4.0'),
'yiwu_gate':('Yiwu International Trade Mart - District 3, Gate 59.jpg','Yiwu International Trade Mart • District 3','iamdanw • CC BY 2.0'),
'yiwu_inside':('Tourist goods in Yiwu International Trade Mart.jpg','Yiwu International Trade Mart • interior real','iamdanw • CC BY 2.0'),
'yiwu_night':('Yiwu night market ap 002.jpg','Yiwu Night Market • cena real','Ariel Palmon • CC BY-SA 3.0'),
'grandview':('Grandview Mall 20250823.jpg','Grandview Mall • Tianhe, 2025','Tim Wu • CC BY-SA 4.0'),
'zhujiang':('Guangzhou Zhujiang New Town 20211029-07.jpg','Zhujiang New Town • Guangzhou','中少 • CC BY-SA 4.0'),
'cruise':('Pearl River Night Cruise.jpg','Pearl River Night Cruise • Guangzhou','Jps3 • domínio público'),
'beijing':('Beijing Lu Pedestrian Mall at Night 1.jpg','Beijing Road • noite','ChinaTravelSavvy • CC BY-SA 3.0'),
'dongguan':('CCP Dongguan Factory.jpg','Fábrica real em Dongguan • referência regional','Jole222 • CC BY-SA 4.0'),
}

def getimg(key):
    fn,cap,cr=P[key]; cache=CACHE/(key+'.jpg')
    if cache.exists():
        try: return Image.open(cache).convert('RGB')
        except: cache.unlink(missing_ok=True)
    url=commons(fn)
    for i in range(4):
        try:
            r=requests.get(url,timeout=60,headers={'User-Agent':'Mozilla/5.0 ChinaGuide/1.0'},allow_redirects=True); r.raise_for_status()
            im=Image.open(io.BytesIO(r.content)).convert('RGB'); im.thumbnail((1800,1800)); im.save(cache,'JPEG',quality=88,optimize=True); return im
        except Exception as e:
            print('retry',key,e); time.sleep(2+i*2)
    raise RuntimeError('Could not download '+key+' '+url)

def wrap(draw,text,font,maxw):
    words=text.split(); lines=[]; cur=''
    for word in words:
        test=(cur+' '+word).strip()
        if draw.textbbox((0,0),test,font=font)[2] <= maxw: cur=test
        else:
            if cur: lines.append(cur)
            cur=word
    if cur: lines.append(cur)
    return lines

def txt(draw,xy,text,font,fill,maxw=None,spacing=5):
    x,y=xy; lines=wrap(draw,text,font,maxw) if maxw else [text]
    for line in lines:
        draw.text((x,y),line,font=font,fill=fill); y += font.size+spacing
    return y

def rounded(draw,box,rad,fill,outline=None,width=1): draw.rounded_rectangle(box,radius=rad,fill=fill,outline=outline,width=width)

def fit(im,box):
    x,y,w,h=box; return ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS,centering=(0.5,0.5))

def photos(canvas,draw,keys,x,y,w,h,caption):
    if len(keys)==1:
        canvas.paste(fit(getimg(keys[0]),(x,y,w,h-112)),(x,y))
    else:
        h1=int((h-122)*0.62); h2=h-122-h1-8
        canvas.paste(fit(getimg(keys[0]),(x,y,w,h1)),(x,y))
        canvas.paste(fit(getimg(keys[1]),(x,y+h1+8,w,h2)),(x,y+h1+8))
    draw.rectangle((x,y+h-112,x+w,y+h),fill=NAVY)
    yy=txt(draw,(x+18,y+h-98),'FOTOS REAIS • '+caption,F(20,True),WHITE,w-36,3)
    txt(draw,(x+18,yy+2),'Fontes/licenças detalhadas no arquivo de créditos.',F(15), '#E8C27A',w-36,2)

D={
'21':dict(date='21/10',title='Fortaleza → Rio de Janeiro',sub='INÍCIO DA MISSÃO • VOO DOMÉSTICO',hotel='Em trânsito • sem hotel',transport='LATAM LA 3982 • FOR → GIG • saída 19h35',agenda=['Chegar ao FOR com antecedência para check-in e despacho.','Separar passaporte, cartões, carregadores, remédios e documentos da etapa internacional.','Embarque para o Rio às 19h35; itens essenciais ficam na bagagem de mão.'],vip='AMBAAR Club FOR • área doméstica após segurança, próximo ao portão 8 • acesso conforme cartão/programa.',meals='Lanche/jantar leve no aeroporto ou a bordo; priorizar hidratação.',leisure='Nenhum. Objetivo é iniciar a viagem descansado.',attention='Não despachar passaporte, remédios, carregadores e uma troca de roupa.',cost='Passagem confirmada • despesas variáveis não consolidadas',photos=['for_check','for_ext'],pcap='Fortaleza Airport'),
'22':dict(date='22/10',title='Rio de Janeiro → Dubai',sub='CONEXÃO INTERNACIONAL • LONGO CURSO',hotel='Em trânsito • a bordo',transport='Emirates EK 248 • GIG → DXB • saída 03h30',agenda=['Conexão de madrugada no RIOgaleão.','Embarque internacional no Terminal 2; conferir bagagem etiquetada até o destino final.','Usar o voo de longo curso para sono, hidratação e adaptação ao fuso.'],vip='Plaza Premium Lounge • T2 internacional • acesso conforme Priority Pass/LoungeKey ou regra vigente.',meals='Refeições a bordo + lounge; evitar excesso de álcool e cafeína.',leisure='Nenhum. Prioridade: descanso.',attention='Conferir no GIG o cartão de embarque até Guangzhou e a etiqueta final da bagagem.',cost='Passagem confirmada • despesas variáveis não consolidadas',photos=['gig','dxb1'],pcap='RIOgaleão + Dubai T3'),
'23':dict(date='23/10',title='Dubai → Guangzhou • chegada 22h',sub='CHEGADA À CHINA',hotel='Sofitel Guangzhou Sunrich',transport='Emirates EK 362 • DXB → CAN • saída 10h15 • chegada 22h00',agenda=['Conexão no Terminal 3 de Dubai.','Voo para Guangzhou; conferir concourse do portão antes de escolher a sala VIP.','Chegada 22h • imigração • bagagem • transfer • check-in no hotel.'],vip='Dubai T3: Marhaba / alternativa no concourse correto (A/B/C) • acesso conforme cartão/programa.',meals='Refeições a bordo; após check-in, sopa, sanduíche ou noodles no hotel.',leisure='Nenhum. Dormir cedo.',attention='Não marcar compromisso após a chegada; manter margem para imigração, bagagem e trânsito.',cost='Estimativa do dia: ¥1.480 • R$1.184',photos=['dxb3','can_arr'],pcap='Dubai T3 + Guangzhou Baiyun T3'),
'24':dict(date='24/10',title='Guangzhou • Canton Fair Fase 2',sub='MAPEAMENTO INICIAL DE FORNECEDORES',hotel='Sofitel Guangzhou Sunrich',transport='Hotel ↔ Canton Fair • transporte local',agenda=['09h30–18h • mapear fornecedores aderentes às prioridades.','Registrar fabricante x trading, aplicação, MOQ, preço inicial, amostra e prazo.','Priorizar embalagens, componentes e itens com potencial real para a operação.'],vip='',meals='Almoço: Canton Fair — Área B / Central Dining. Jantar: Le Chinois (Sofitel).',leisure='Noite tranquila; caminhada curta somente se houver energia.',attention='Não confundir volume de catálogos com resultado: cada contato precisa de aplicação e próximo passo.',cost='Estimativa do dia: ¥1.360 • R$1.088',photos=['fair','fair_air'],pcap='Canton Fair Complex'),
'25':dict(date='25/10',title='Guangzhou • Canton Fair Fase 2',sub='APROFUNDAMENTO + LAZER',hotel='Sofitel Guangzhou Sunrich',transport='Hotel ↔ Canton Fair • transporte local',agenda=['Revisitar fornecedores pré-selecionados e eliminar opções fracas.','Comparar especificação, MOQ, personalização, preço, prazo e amostras.','Classificar A/B/C e fechar pendências técnicas antes de sair da feira.'],vip='',meals='Almoço: noodles ou claypot rice na feira. Jantar: Taste Soar / Da Tou Hui.',leisure='20h–22h • Huacheng Square + Zhujiang New Town + Canton Tower (exterior).',attention='Preservar energia: o lazer é próximo e não deve comprometer o dia técnico seguinte.',cost='Estimativa do dia: ¥1.330 • R$1.064',photos=['fair','tower'],pcap='Canton Fair + Huacheng/Canton Tower'),
'26':dict(date='26/10',title='Guangzhou / Foshan • visitas industriais',sub='DIA TÉCNICO',hotel='Sofitel Guangzhou Sunrich',transport='Deslocamentos terrestres conforme confirmação das fábricas',agenda=['Duas visitas previstas: automação/processo + pouch/refil.','Checar capacidade real, velocidade, setups, perdas, limpeza, segurança e qualidade.','Perguntar sobre peças, assistência, instalação, treinamento, prazo e custo total instalado.'],vip='',meals='Almoço técnico próximo às fábricas. Jantar: BingSheng Mansion.',leisure='Nenhum. Consolidar fotos, contatos e observações no retorno.',attention='As fotos são referências industriais reais; não representam os fornecedores específicos da agenda.',cost='Estimativa do dia: ¥1.400 • R$1.120',photos=['factory1','factory2'],pcap='referências industriais reais'),
'27':dict(date='27/10',title='Guangzhou → Yiwu',sub='FECHAMENTO FASE 2 + DESLOCAMENTO',hotel='Mercure Yiwu International Trade City',transport='MODAL A DEFINIR PELO GRUPO — não tratar como voo confirmado',agenda=['Manhã: revisitar apenas fornecedores com pendência concreta.','Fechar cotação, amostras, MOQ, personalização e contatos de exportação.','Deslocar para Yiwu; após chegada, organizar amostras e plano dos dias 28–29.'],vip='Somente se o modal for aéreo: confirmar lounge do aeroporto efetivamente usado; em YIW, opção doméstica conforme elegibilidade.',meals='Almoço rápido antes do deslocamento. Jantar: Sultan Turkish Restaurant.',leisure='Descanso após chegada.',attention='O V6 FINAL mantém o meio de transporte em aberto; decidir por tempo útil, confiabilidade e bagagens.',cost='Estimativa do dia: ¥2.505 • R$2.004',photos=['yiwu_view','yiwu_gate'],pcap='Yiwu International Trade City'),
'28':dict(date='28/10',title='Yiwu • mercado e fornecedores',sub='EMBALAGENS • COMPONENTES • UNOLAR HOME',hotel='Mercure Yiwu International Trade City',transport='Deslocamentos locais / Yiwu International Trade City',agenda=['Buscar bombas, gatilhos, tampas, válvulas, pouches e componentes funcionais.','Avaliar mopas, refis, microfibras, escovas, kits e itens UnoLar Home.','Registrar fabricante x trading, material, rosca/dosagem, MOQ, personalização, embalagem e cubagem.'],vip='',meals='Almoço: food court do mercado. Jantar: Santing Road Night Market.',leisure='20h–22h30 • night market: espetinhos, dumplings, noodles e chá.',attention='Priorizar fornecedor capaz de personalizar e comprovar origem; quantidade de itens vistos não é KPI.',cost='Estimativa do dia: ¥785 • R$628',photos=['yiwu_gate','yiwu_night'],pcap='Yiwu Trade Mart + Night Market'),
'29':dict(date='29/10',title='Yiwu • bases e semiacabados',sub='CONCENTRADOS • OEM/ODM • NOVAS CATEGORIAS',hotel='Mercure Yiwu International Trade City',transport='Deslocamentos locais / reuniões no mercado e entorno',agenda=['Buscar bases, concentrados, sistemas pré-formulados e produtos semiacabados.','Confirmar composição/faixa, teor ativo, rendimento, estabilidade, documentação e prazo de validade.','Separar fabricante real de distribuidor; levantar MOQ, private label, amostra e cronograma de testes.'],vip='',meals='Almoço: City Bistro. Jantar: Bosphorus Turkish Restaurant.',leisure='Noite de recuperação; caminhada curta somente se houver energia.',attention='Yiwu não é o principal polo químico; objetivo é identificar fabricantes/desenvolvedores e preparar auditorias/testes.',cost='Estimativa do dia: ¥965 • R$772',photos=['yiwu_inside','yiwu_view'],pcap='interior + vista do Yiwu Trade City'),
'30':dict(date='30/10',title='Yiwu → Guangzhou',sub='FECHAMENTO + RETORNO A GUANGZHOU',hotel='Guangzhou Marriott Hotel Tianhe',transport='MODAL A DEFINIR PELO GRUPO — manter margem para check-in no hotel',agenda=['Manhã: fechar pendências, amostras, propostas e contatos de Yiwu.','Separar itens que exigem validação técnica, comercial ou regulatória no Brasil.','Retornar a Guangzhou e fazer check-in no Marriott Tianhe.'],vip='Se houver voo: lounge somente após confirmação do aeroporto, terminal e programa de acesso.',meals='Almoço no deslocamento. Jantar: Man Ho / opção no Marriott Tianhe.',leisure='Tianhe + Grandview Mall • lojas, cafés e caminhada leve.',attention='Não registrar voo YIW→CAN como confirmado enquanto o modal permanecer em aberto.',cost='Estimativa do dia: ¥3.190 • R$2.552',photos=['yiwu_view','grandview'],pcap='Yiwu + Grandview Mall/Tianhe'),
'31':dict(date='31/10',title='Guangzhou • Canton Fair Fase 3',sub='HIGIENE • LAVANDERIA • PET • OEM/ODM',hotel='Guangzhou Marriott Hotel Tianhe',transport='Hotel ↔ Canton Fair • transporte local',agenda=['09h30–18h • mapear higiene, lavanderia, pet e private label.','Comparar capacidade fabril, MOQ, certificações, personalização e embalagem.','Separar oportunidades imediatas de itens que exigem desenvolvimento técnico.'],vip='',meals='Almoço rápido na Canton Fair. Jantar: Guangzhou Restaurant.',leisure='20h30–22h • Pearl River Night Cruise, com skyline e Canton Tower iluminada.',attention='Reservar o cruzeiro em faixa que permita sair da feira, jantar e chegar ao píer sem corrida.',cost='Estimativa do dia: ¥1.700 • R$1.360',photos=['fair_air','cruise'],pcap='Canton Fair + Pearl River Night Cruise'),
'01':dict(date='01/11',title='Guangzhou • Canton Fair Fase 3',sub='VALIDAÇÃO TÉCNICA + APROFUNDAMENTO',hotel='Guangzhou Marriott Hotel Tianhe',transport='Hotel ↔ Canton Fair • transporte local',agenda=['Aprofundar somente fornecedores com aderência comprovada.','Fechar amostras, preços, MOQ, prazos, documentação e próximos passos.','Organizar ranking final por categoria antes do encerramento do dia.'],vip='',meals='Almoço rápido na feira. Jantar: Tao Tao Ju — Beijing Road.',leisure='19h30–22h • Beijing Road: caminhada, compras, dim sum e sobremesa.',attention='Última noite turística: evitar agenda extensa e preservar energia para Dongguan.',cost='Estimativa do dia: ¥1.350 • R$1.080',photos=['fair','beijing'],pcap='Canton Fair + Beijing Road à noite'),
'02':dict(date='02/11',title='Dongguan • fábricas',sub='VISITAS TÉCNICAS • DIA INDUSTRIAL',hotel='Guangzhou Marriott Hotel Tianhe',transport='Guangzhou ↔ Dongguan • deslocamento terrestre',agenda=['Visitas previstas: Resun Auway + UFine/Lwash, sujeitas à confirmação final.','Auditar linha, qualidade, produtividade, automação, manutenção e rastreabilidade.','Registrar evidências e riscos; fechar responsáveis e pendências antes de deixar cada planta.'],vip='',meals='Almoço técnico próximo à fábrica. Jantar leve no retorno a Guangzhou.',leisure='Nenhum.',attention='Foto externa é de uma fábrica real em Dongguan e as internas são referência industrial; não são os fornecedores confirmados.',cost='Estimativa do dia: ¥1.400 • R$1.120',photos=['dongguan','factory2'],pcap='Dongguan + referência industrial real'),
'03':dict(date='03/11',title='Guangzhou • fechamento + aeroporto',sub='REUNIÕES FINAIS • AMOSTRAS • CHECK-OUT',hotel='Guangzhou Marriott Hotel Tianhe • checkout',transport='Transfer ao CAN T3 à noite • EK363 parte 00h15 de 04/11',agenda=['Consolidar reuniões finais, amostras, cotações e pendências.','Separar bagagem despachada x itens essenciais e documentos.','Chegar cedo ao CAN T3 para check-in internacional e sala VIP.'],vip='L35 Lounge • CAN T3 internacional • acesso conforme DragonPass/cartão/programa e regra vigente.',meals='Almoço de negócios. Jantar/lanche no aeroporto ou lounge.',leisure='Nenhum.',attention='O voo sai 00h15 de 04/11; 03/11 deve terminar no aeroporto, sem passeio de última hora.',cost='Estimativa do dia: ¥560 • R$448',photos=['can_dep','can_arr'],pcap='Guangzhou Baiyun Terminal 3'),
'04':dict(date='04/11',title='Guangzhou → Dubai → Rio → Fortaleza',sub='RETORNO AO BRASIL • 3 TRECHOS',hotel='Em trânsito',transport='EK363 CAN→DXB 00h15 • EK247 DXB→GIG 08h05 • G3 2058 GIG→FOR 21h35',agenda=['00h15 • Guangzhou → Dubai.','08h05 • Dubai → Rio de Janeiro.','21h35 • Rio de Janeiro → Fortaleza.'],vip='Dubai T3: Marhaba no concourse do portão. GIG: Plaza Premium doméstica, conforme elegibilidade e horário.',meals='Refeições a bordo + lounges nas conexões; hidratar e reduzir cafeína.',leisure='Nenhum. Usar conexões para banho, alimentação, carga de eletrônicos e descanso.',attention='Confirmar concourses e portões no cartão de embarque; não presumir a mesma sala VIP para todos os trechos.',cost='Passagens confirmadas • despesas variáveis não consolidadas',photos=['dxb1','gig'],pcap='Dubai T3 + RIOgaleão'),
'05':dict(date='05/11',title='Fortaleza • chegada 00h50',sub='FIM DA MISSÃO',hotel='Casa / descanso',transport='Chegada prevista do G3 2058 às 00h50',agenda=['Desembarque e retirada de bagagem.','Separar amostras e documentos para triagem posterior.','Não marcar reunião pela manhã; reservar período de recuperação.'],vip='',meals='Alimentação conforme necessidade após a chegada.',leisure='Descanso.',attention='No próximo dia útil: consolidar fornecedores, amostras, cotações e plano de testes; evitar decisões ainda sob efeito do deslocamento.',cost='Sem custo diário consolidado no material-base',photos=['for_ext','for_check'],pcap='Aeroporto de Fortaleza'),
}

PAGES=[('1','21–23/10',['21','22','23']),('2','24–26/10',['24','25','26']),('3','27–29/10',['27','28','29']),('4','30/10–01/11',['30','31','01']),('5','02–05/11',['02','03','04','05'])]

def card(canvas,draw,d,x,y,w,h):
    rounded(draw,(x,y,x+w,y+h),28,WHITE,'#D7DEE8',3)
    px=x+32; py=y+32; pw=600; ph=h-64
    photos(canvas,draw,d['photos'],px,py,pw,ph,d['pcap'])
    tx=px+pw+38; tw=w-(tx-x)-34; yy=y+34
    rounded(draw,(tx,yy,150,64) if False else (tx,yy,tx+150,yy+64),14,NAVY)
    draw.text((tx+75,yy+32),d['date'],font=F(31,True),fill=WHITE,anchor='mm')
    txt(draw,(tx+174,yy+5),d['title'],F(31,True),NAVY,tw-174,4); yy+=76
    yy=txt(draw,(tx,yy),d['sub'],F(19,True),GOLD,tw,3)+13
    def sec(label,val,fs=20,bold=False,color=NAVY,space=12):
        nonlocal yy
        draw.text((tx,yy),label,font=F(17,True),fill=GOLD); yy+=24
        yy=txt(draw,(tx,yy),val,F(fs,bold),color,tw,4)+space
    sec('HOTEL',d['hotel'],20)
    sec('VOO / TRANSPORTE',d['transport'],19,True,RED if 'MODAL' in d['transport'] else NAVY)
    draw.text((tx,yy),'AGENDA',font=F(17,True),fill=GOLD); yy+=26
    for a in d['agenda']:
        yy=txt(draw,(tx+18,yy),'• '+a,F(18),NAVY,tw-18,3)+3
    yy+=4
    if d['vip']:
        # small highlighted lounge box
        lines=wrap(draw,d['vip'],F(17,True),tw-34); bh=42+len(lines)*22
        rounded(draw,(tx-8,yy-4,tx+tw,yy+bh),14,'#FFF7E8','#E4B864',2)
        draw.text((tx+10,yy+8),'SALA VIP',font=F(16,True),fill=GOLD); yy+=30
        for ln in lines:
            draw.text((tx+10,yy),ln,font=F(17,True),fill=NAVY); yy+=22
        yy+=14
    sec('ALIMENTAÇÃO',d['meals'],17)
    sec('LAZER',d['leisure'],17,False,GREEN,8)
    # pinned attention and cost
    ay=y+h-155
    rounded(draw,(tx,ay,tx+tw,ay+76),12,PALE)
    txt(draw,(tx+14,ay+12),'ATENÇÃO: '+d['attention'],F(15,True),RED,tw-28,2)
    rounded(draw,(tx,y+h-66,tx+tw,y+h-22),10,NAVY)
    draw.text((tx+16,y+h-54),d['cost'],font=F(18,True),fill=WHITE)


def page(part,drange,days):
    ch=1050 if len(days)==3 else 980
    H=HEADER+len(days)*ch+(len(days)-1)*GAP+FOOTER
    im=Image.new('RGB',(W,H),CREAM); d=ImageDraw.Draw(im)
    d.line((50,70,360,70),fill=GOLD,width=4); d.line((50,70,50,155),fill=GOLD,width=4)
    d.line((1750,70,1440,70),fill=GOLD,width=4); d.line((1750,70,1750,155),fill=GOLD,width=4)
    d.text((900,76),'Missão China 2026',font=F(58,True),fill=NAVY,anchor='mm')
    d.text((900,132),'GUIA VISUAL REAL • roteiro operacional • salas VIP • valores por pessoa',font=F(24,True),fill=GOLD,anchor='mm')
    rounded(d,(650,162,1150,222),20,NAVY,GOLD,3); d.text((900,192),f'PARTE {part} DE 5 • {drange}',font=F(24,True),fill=WHITE,anchor='mm')
    y=HEADER
    for day in days:
        card(im,d,D[day],30,y,W-60,ch); y+=ch+GAP
    fy=H-FOOTER+12; d.line((60,fy,1740,fy),fill=GOLD,width=2)
    d.text((60,fy+25),'Somente fotografias reais. Imagens de fábricas genéricas são identificadas como referência e não como fornecedor confirmado.',font=F(15),fill=MUTED)
    d.text((60,fy+53),'Salas VIP dependem de cartão/programa, terminal, portão e regras vigentes no dia. Guangzhou ↔ Yiwu permanece com modal a definir.',font=F(15),fill=MUTED)
    d.text((60,fy+81),'Base operacional: Missão China 2026 — V6 FINAL. Fotos: Wikimedia Commons; créditos completos em generated/CREDITOS.txt.',font=F(15),fill=MUTED)
    fn=f'Missao_China_2026_REAL_Parte_{part}.jpg'; im.save(OUT/fn,'JPEG',quality=84,optimize=True,progressive=True); print(fn,im.size)

credits=['MISSÃO CHINA 2026 — CRÉDITOS DAS FOTOGRAFIAS REAIS','']
for k,(fn,cap,cr) in P.items(): credits += [f'{k}: {cap}',f'Arquivo: {fn}',f'Crédito/licença: {cr}',f'Fonte: https://commons.wikimedia.org/wiki/File:{quote(fn)}','']
(OUT/'CREDITOS.txt').write_text('\n'.join(credits),encoding='utf-8')
for p,r,ds in PAGES: page(p,r,ds)
