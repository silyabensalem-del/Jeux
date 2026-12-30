// Livret d'accueil A4 : une seule description, deux sorties (PDF et Word à formes modifiables)
const fs=require('fs'),d=require('docx'),{execSync}=require('child_process'),{chromium}=require('playwright');
const R='EF3F34',O='F89410',Y='FFCB1F',B='26408F',G='36B995',K='F597B8',W='FFFFFF',INK='1F2A4D';
const OUT=__dirname+'/../Livret_Accueil_EDLC',img=n=>`${__dirname}/images/${n}.png`,b64=n=>'data:image/png;base64,'+fs.readFileSync(img(n)).toString('base64');
const nb=s=>s.replace(/ ([?!:;»%€])/g,'\u00a0$1').replace(/« /g,'«\u00a0').replace(/(\d) (\d{3})/g,'$1\u00a0$2').replace(/(\d) (mois|ans|jours|octobre|novembre|décembre|janvier|juin)/g,'$1\u00a0$2').replace(/1er janvier/g,'1er\u00a0janvier');
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
// paragraphe : texte (**gras**), taille pt, graisse, couleur, options {a,lh,after,link}
const p=(t,s=11,b=400,c=INK,o={})=>({t:nb(t),s,b,c,lh:1.42,after:0,a:'left',...o});
const pages=[];let P,meas;
const newPage=(bg,notes=[])=>{P={bg,el:[],notes};pages.push(P)};
const phtml=x=>{const r=x.t.split(/(\*\*.+?\*\*)/).filter(Boolean).map(r=>r.startsWith('**')?`<b>${esc(r.slice(2,-2))}</b>`:esc(r)).join('');return `<p style="font-size:${x.s}pt;font-weight:${x.b};color:#${x.c};line-height:${x.s*x.lh}pt;margin-bottom:${x.after}px;text-align:${x.a}">${x.link?`<a href="${x.link}">${r}</a>`:r}</p>`};
const H=(ps,w)=>meas.evaluate(([h,w])=>{const e=document.getElementById('m');e.style.width=w+'px';e.innerHTML=h;return e.getBoundingClientRect().height},[ps.map(phtml).join(''),w]);
const box=(x,y,w,h,fill,o={})=>P.el.push({k:'box',x,y,w,h,fill,r:0,...o});
const pic=(n,x,y,w,h,alt='')=>P.el.push({k:'img',n,x,y,w,h,alt});
const text=async(x,y,w,ps,o={})=>{ps=[].concat(ps);const h=o.h||await H(ps,w);if(o.h){const n=await H(ps,w);if(n>o.h+1)console.log('DEBORDE p',pages.length,ps[0].t.slice(0,40),n,o.h)}P.el.push({k:'box',x,y,w,h,ps,pad:0,...o,h});return h};
// carte arrondie avec texte ; hauteur auto ou fixée
const card=async(x,y,w,ps,o={})=>{ps=[].concat(ps);const pad=o.pad??20,pt=o.top??pad,n=await H(ps,w-2*pad)+pt+pad;const h=o.h||n;if(n>h+1)console.log('DEBORDE p',pages.length,ps[0].t.slice(0,40),n,h);P.el.push({k:'box',x,y,w,h,fill:W,r:22,ps,...o,pad,pt,h});return h};
const row=async(x,y,w,gap,cards,o={})=>{const n=cards.length,cw=(w-gap*(n-1))/n,pad=o.pad??20;const hs=await Promise.all([cards[0]].map(()=>0));let m=0;for(const c of cards)m=Math.max(m,await H(c.ps,cw-2*pad)+(o.top??pad)+pad);for(let i=0;i<n;i++)await card(x+i*(cw+gap),y,cw,cards[i].ps,{...o,fill:cards[i].fill||W,h:m});return{h:m,cw}};
const dot=(x,y,s,fill,t,c=W,pt=15)=>P.el.push({k:'box',x,y,w:s,h:s,fill,r:s/2,ps:[p(t,pt,700,c,{a:'center',lh:1.3})],pad:0,v:'middle'});
const foot=async c=>{const n=pages.length;await text(60,1070,400,p('Entrepreneurs de la Cité  |  Livret d’accueil',8.5,600,c),{h:20});await text(654,1066,80,p(''+n,12,700,c,{a:'right'}),{h:26})};
const X=60,L=674,h1=(t,c,s=34)=>p(t,s,700,c,{lh:1.12}),h2=(t,c=B,s=18)=>p(t,s,700,c,{lh:1.25});

const build=async()=>{
// 1 couverture
newPage(B);
box(60,56,262,92,W,{r:22});pic('logo_edlc',80,72,202,60,'Logo Entrepreneurs de la Cité');
await text(X,212,L,[p('Livret',76,700,W,{lh:1.06}),p('d’accueil',76,700,Y,{lh:1.06})]);
await text(X,440,420,p('Des assurances professionnelles à tarif solidaire',17,600,W,{lh:1.35}));
box(-203,560,1200,1200,W,{r:600,rond:1});
pic('bulle_chat',178,634,122,153);pic('bulle_cafe',500,622,122,153);
pic('groupe',0,1123-302-1,794,302,'Six entrepreneurs côte à côte');
// 2 sommaire
newPage(Y);
await text(X,70,L,h1('Au programme',B,42));
const som=[['Qui sommes-nous ?',R,3],['Vos contrats d’assurance',B,8],['La bonne démarche',O,11],['Bénéficiaires de l’Agefiph',G,12],['Vos services gratuits',K,13]];
for(let i=0;i<5;i++){const y=170+i*94;box(X,y,L,76,W,{r:38});dot(X+10,y+10,56,som[i][1],''+(i+1),som[i][1]==K?B:W,18);
 await text(X+90,y+22,450,p(som[i][0],16.5,700,B,{lh:1.45,link:'#p'+som[i][2]}),{h:34});await text(X+560,y+22,84,p('p. '+som[i][2],13,600,B,{a:'right',lh:1.8}),{h:34})}
await card(X,856,316,[p('Une question ?',15,700,W,{after:8}),p('Écrivez-nous de préférence par mail :',10.5,600,W,{after:4}),p('contact@entrepreneursdelacite.org',10.5,700,Y,{link:'mailto:contact@entrepreneursdelacite.org'})],{fill:B,pad:20});
pic('conseillere',330,694,464,370,'Conseillère EDLC');await foot(B);
// 3 qui sommes-nous
newPage(W);box(0,0,798,386,R);
await text(X,70,L,h1('Qui sommes-nous ?',W,40));
await text(X,156,L,p('Entrepreneurs de la Cité est une **Fondation reconnue d’utilité publique** qui œuvre en faveur d’une assurance plus inclusive, en permettant à des entrepreneurs accompagnés par un réseau d’aide à la création d’entreprise d’accéder à des solutions de protection adaptées.',14.5,600,W,{lh:1.5}));
await text(X,424,L,h2('Notre mission repose sur trois piliers',B,20));
{const y=478,t=[['Prévenir','Sensibiliser les entrepreneurs aux risques liés à leur activité.',K,'bulle_x',B],['Protéger','Faciliter l’accès à des solutions d’assurance adaptées et accessibles.',Y,'bouclier',B],['Temporalité','Nous accompagnons les entrepreneurs durant les 4 premières années pour les aider à démarrer. Au bout de 4 ans, ils partent vers le marché classique de l’assurance.',B,'horloge',W]];
 const {cw}=await row(X,y,L,16,t.map(([a,b,f,,c])=>({fill:f,ps:[p(a,15,700,c,{after:6}),p(b,10.5,600,c)]})),{top:112,pad:18});
 pic('ordinateur',X+16,y+20,80,80);pic('bouclier',X+cw+32,y+20,80,80);pic('horloge',X+2*(cw+16)+16,y+20,80,80)}
pic('groupe',107,846,580,221,'Six entrepreneurs côte à côte');box(X,1066,L,2,'D5DAEA');await foot(B);
// 4 modèle
newPage(B);
await text(X,70,L,h1('La singularité de notre modèle',W,31));
let y=140;y+=await text(X,y,L,p('En rejoignant Entrepreneurs de la Cité, vous ne souscrivez pas simplement un contrat d’assurance : vous rejoignez **une Fondation qui inscrit son action dans une démarche sociale et solidaire**.',12.5,400,W,{lh:1.5}))+12;
y+=await text(X,y,L,p('Notre vocation n’est pas de générer du profit, mais de permettre aux entrepreneurs accompagnés de protéger leur activité professionnelle et leur personne, en leur donnant accès à des solutions d’assurance.',12.5,400,W,{lh:1.5}))+28;
box(X,y,L,176,Y,{r:28});await text(X+30,y+16,L-60,p('20 à 50 %',62,700,B,{lh:1.2}));await text(X+32,y+122,L-60,p('de moins que les tarifs du marché traditionnel',15,700,B));y+=204;
y+=await card(X,y,L,[p('Où va votre cotisation ?',17,700,R,{after:8}),p('Cette accessibilité est rendue possible grâce à un modèle économique singulier : nos frais de gestion et de fonctionnement sont financés principalement par du mécénat privé.',11.5,400,INK,{after:8}),p('Ainsi, votre cotisation ne contribue pas au financement du fonctionnement de notre Fondation, mais correspond à la prime d’assurance reversée à l’assureur pour couvrir les risques et indemniser les sinistres.',11.5,600,B)],{pad:28});
pic('tasse',236,860,350,183,'Tasse de café EDLC');pic('bulle_sourire',610,800,100,125);pic('bulle_chat',118,806,100,125);await foot(W);
// 5 taille humaine
newPage(W);
await text(X,70,L,h1('Une structure à taille humaine',B,31));
{const n=['bleu','jaune','vert','orange','rose','rouge'];n.forEach((c,i)=>pic('tuile_'+c,X+(i%3)*232,146+(i/3|0)*170,210,150))}
y=500;y+=await card(X,y,L,p('Chez Entrepreneurs de la Cité, vous n’êtes pas simplement un numéro de contrat.',18,700,W,{lh:1.35,a:'center'}),{fill:R,pad:26})+28;
y+=await text(X,y,L,[p('Nous sommes une structure à taille humaine, qui privilégie la proximité et la qualité de la relation avec ses adhérents.',11.5,400,INK,{after:10,lh:1.5}),p('Ce modèle implique toutefois certaines particularités dans notre organisation. Nous disposons d’une équipe restreinte et, contrairement aux acteurs traditionnels de l’assurance, nous ne bénéficions pas d’un réseau d’agences réparties sur l’ensemble du territoire.',11.5,400,INK,{lh:1.5})])+22;
await card(X,y,L,[p('Pourquoi ce rendez-vous d’accueil ?',14,700,B,{after:6}),p('C’est pourquoi nous avons souhaité organiser ce rendez-vous d’accueil : pour vous permettre de mieux comprendre notre fonctionnement, vous donner toutes les clés pour faciliter nos échanges et vous faire découvrir l’ensemble des services et des ressources que nous mettons à votre disposition.',11.5,600,B,{lh:1.5})],{fill:Y,pad:26});await foot(B);
// 6 valeurs
newPage(K,['Valeurs (p. 6) : reprises du livret d’accueil 2026, p. 5. J’ai retiré « situation de fragilité » et « vulnérables », dans le même esprit que la remarque du document d’origine.']);
await text(X,70,L,h1('Nos valeurs',B,42));
{const v=[['Optimistes','Nous sommes convaincus que chacun peut trouver sa place dans une économie plus inclusive, plus juste, plus solidaire.','jaune',Y],['Solidaires','Nous accompagnons celles et ceux qui créent leur emploi en empruntant la voie audacieuse de la création d’entreprise.','orange',R],['Engagés','Nous fédérons les acteurs de l’entrepreneuriat et de l’assurance qui partagent nos valeurs et convictions.','rouge',B],['Idéalistes','Nous croyons en un monde qui ne laisse personne en dehors du cercle de la protection.','bleu',G]];
 for(let i=0;i<4;i++){const yy=176+i*216,l=i%2==0,tx=l?X+248:X+30;box(X,yy,L,196,W,{r:28});pic('tuile_'+v[i][2],l?X+22:X+L-232,yy+23,210,150);
  box(tx,yy+30,44,7,v[i][3],{r:3.5});await text(tx,yy+44,396,[p(v[i][0],19,700,B,{after:3}),p(v[i][1],11.5,400,INK,{lh:1.45})])}}await foot(B);
// 7 chiffres
newPage(W,['Chiffres (p. 7) : repris du livret d’accueil 2026, p. 5. À actualiser si besoin.','Partenaires (p. 7) : emplacement réservé au dessin en cours de réalisation.']);
await text(X,70,L,h1('Nos chiffres clés',B,42));
{const c=[['19','ans d’expérience',R,W],['11 741','assurés depuis 2007',B,W],['+ de 300','activités couvertes',Y,B],['89 %','de taux de survie post-sinistre',K,B],['11','salariés',O,B],['15','ambassadeurs',B,W]];
 for(let i=0;i<6;i++){const xx=X+(i%2)*345,yy=166+(i/2|0)*164;box(xx,yy,329,148,c[i][2],{r:28});await text(xx+24,yy+20,290,p(c[i][0],40,700,c[i][3],{lh:1.2}));await text(xx+26,yy+92,290,p(c[i][1],13,600,c[i][3]))}}
await text(X,694,L,h2('Nos partenaires',B,20));box(X,740,L,300,W,{r:28,stroke:B,dash:1});
await text(X+40,872,L-80,p('Emplacement réservé au dessin des partenaires EDLC',11,600,'5B6690',{a:'center'}));await foot(B);
// 8-9 contrats
const alertPs=al=>[p('Points d’alerte',11,700,B,{after:5}),...al.map((x,i)=>p(x,10.5,400,B,{after:i<al.length-1?6:0}))];
const produit=async(yy,c,t,px,desc,al)=>{const dp=[p(t,14.5,700,B,{lh:1.25,after:3}),p(px,10.5,600,c==O?'B85F00':c==G?'1C7A5E':c==K?B:c,{after:7}),...desc.map((x,i)=>p(x,10.5,400,INK,{after:i<desc.length-1?5:0}))];const h1_=await H(dp,404),h2_=await H(alertPs(al),156)+32,h=Math.max(h1_+50,h2_+40);
 box(X,yy,L,h,W,{r:24});box(X+24,yy+20,44,7,c,{r:3.5});await text(X+24,yy+34,404,dp);await card(X+L-210,yy+18,192,alertPs(al),{fill:Y,r:16,pad:18,top:16,h:h-36});return h};
newPage(B,['Contrats (p. 8 et 9) : descriptions et tarifs repris du livret d’accueil 2026, p. 9. Tarifs à confirmer avant diffusion.','Points d’alerte (p. 8 et 9) : seuls ceux de la prévoyance étaient rédigés. Les autres viennent de la consigne générale du document (stock, activités, adresse), du livret 2026 et de la FAQ du site. À valider par la gestion.']);
await text(X,64,L,h1('Vos contrats d’assurance',W,34));
y=124;y+=await card(X,y,L,[p('Le bon réflexe : prévenez-nous de tout changement',14,700,W,{after:5}),p('Montant de votre stock, changement ou ajout d’activité, changement d’adresse : signalez-le-nous sans attendre, pour que votre contrat reste adapté à votre situation.',11,600,W)],{fill:R,pad:24,top:20})+18;
y+=await text(X,y,L,h2('Assurer votre activité',Y,18))+12;
y+=await produit(y,R,'Responsabilité civile professionnelle','Entre 9 € et 16,50 € par mois',['Elle vous couvre en cas d’erreur professionnelle, de retard dans la livraison de la prestation, de négligence ou d’omission, de défaut de conseil.'],['Déclarez toutes vos activités, y compris celles ajoutées en cours de contrat.'])+14;
y+=await produit(y,O,'Multirisque professionnelle','À domicile : 8,50 € à 13 € par mois. Avec local : 16 € à 24 € par mois',['**À domicile :** le contenu professionnel est couvert en cas de vol et vandalisme, dégât des eaux, incendie.','**Avec local :** local, matériel et marchandises sont protégés en cas de tempête, catastrophe naturelle, vol et vandalisme, dégât des eaux, incendie, perte de denrées périssables et marchandises transportées, bris de vitres (vitrines, enseignes).'],['Prévenez-nous si le montant de votre stock change.','Signalez tout changement d’adresse.'])+14;
y+=await produit(y,G,'Responsabilité civile décennale','Entrepreneurs du bâtiment. Sur devis, à partir de 56 € par mois',['Elle couvre les dommages matériels et corporels dont vous êtes responsable en cours de chantier, les dommages à l’ouvrage pendant les travaux et après les travaux (garantie décennale), ainsi que la défense pénale et recours.'],['Obligatoire pour pouvoir faire un chantier.','Signalez tout ajout d’activité.','Préavis de résiliation : 1 mois.']);console.log('p8',y);await foot(W);
newPage(B,['Prévoyance (p. 9) : le document indiquait « 6 mois de reprise d’activité en chaque arrêt ». J’ai compris « entre chaque arrêt ». À valider.']);
y=64;y+=await text(X,y,L,h1('Vos revenus et votre santé',W,30))+18;
y+=await produit(y,K,'Prévoyance','Incapacité temporaire totale de travail. 14,50 € par mois',['Une indemnité journalière de 30 € pendant 90 jours (dont la franchise de 10 jours) est versée en cas d’arrêt de travail suite à un arrêt maladie, un accident ou une hospitalisation.','Le versement est possible dès la 1re année d’activité, quels que soient vos revenus.'],['**10 jours** de franchise.','**6 mois** de reprise d’activité entre chaque arrêt.'])+16;
y+=await produit(y,R,'Complémentaire santé','35 € par mois par adulte, à partir de 21 € par enfant',['Une mutuelle « 100 % santé » : panier optique et dentaire de base avec un reste à charge de 0 €, et tiers payant.','Le même tarif à 18 ou à 65 ans, et la gratuité à partir du troisième enfant.'],['Préavis de résiliation : 2 mois avant la fin de l’année.'])+30;
y+=await text(X,y,L,h1('Des services inclus',W,24))+16;
y+=await produit(y,G,'Protection juridique','Gratuite',['Un accompagnement en cas de litige avec un tiers, en partenariat avec CFDP.'],['Service ouvert à tous nos adhérents.'])+16;
y+=await produit(y,O,'Local Sécur’','Gratuit',['La visite d’un expert, de 30 à 45 minutes, pour contrôler les installations de votre local et vous alerter sur les risques éventuels.'],['À demander **avant** la signature du bail.']);console.log('p9',y);await foot(W);
// 10 dates + définitions
newPage(W,['Dates clés (p. 10) : préavis issus de la FAQ du site, 2 mois (santé, prévoyance, RC pro, multirisque) et 1 mois (décennale). Le 31 octobre et le 30 novembre en sont déduits. À valider, en particulier pour la santé.','Définitions (p. 10) : rédigées pour ce livret, seuls les trois mots figuraient dans le document. À valider.']);
await text(X,70,L,h1('Les dates clés',B,42));
{const t=[['31','octobre','Date limite pour demander la résiliation de vos contrats santé, prévoyance, responsabilité civile et multirisque professionnelles (2 mois de préavis).',K,B],['30','novembre','Date limite pour demander la résiliation de votre contrat décennale (1 mois de préavis).',Y,B],['31','décembre','Échéance annuelle de tous vos contrats, qui fonctionnent en année civile.',B,W]];
 const {h}=await row(X,166,L,16,t.map(([a,b,c,f,k])=>({fill:f,ps:[p(a,46,700,k,{lh:1.1}),p(b,17,700,k,{after:10}),p(c,10.5,600,k)]})),{pad:20,top:20});y=166+h+44}
box(0,y,798,1125-y,R);y+=44;y+=await text(X,y,L,h1('Quelques définitions',W,32))+24;
for(const [a,b] of [['Franchise','La part qui reste à votre charge en cas de sinistre. Elle s’exprime en euros ou, pour un arrêt de travail, en jours non indemnisés.'],['Exclusion','Une situation, un dommage ou une activité que votre contrat ne couvre pas.'],['Plafond de garantie','Le montant maximum que l’assureur peut vous verser pour une garantie.']])y+=await card(X,y,L,[p(a,16,700,R,{after:3}),p(b,11.5,400,INK)],{pad:24,top:18})+14;
console.log('p10',y);await foot(W);
// 11 démarches
newPage(Y,['Déclarer un sinistre (p. 11) : complété avec la FAQ du site (téléphone, mail, espace adhérent, photos, 5 jours ouvrés). Le délai de 2 jours pour un vol vient d’un mémento de 2021. À valider.','Cotisations et incident de paiement (p. 11) : complétés avec la FAQ du site, seuls les titres figuraient dans le document. À valider par la gestion.','Cessation d’activité (p. 11) : la FAQ du site cite le certificat de radiation pour la décennale. À valider pour les autres contrats.']);
y=60;y+=await text(X,y,L,h1('À chaque situation, la bonne démarche',B,32))+12;
y+=await text(X,y,L,p('La qualité de votre protection dépend de la qualité des informations que vous nous transmettez et du respect des délais.',12.5,600,B))+20;
{const s=[['Contacter Entrepreneurs de la Cité',['Privilégiez les échanges par mail : **contact@entrepreneursdelacite.org**','Par téléphone : 04 37 24 52 70'],B],['Déclarer un sinistre',['Déclarez-le par mail, par téléphone ou depuis votre espace adhérent, dans les **5 jours ouvrés** après en avoir eu connaissance (**2 jours ouvrés en cas de vol**, avec un dépôt de plainte).','Prenez tout de suite des photos : elles aideront au traitement de votre demande.'],R],['Régler ses cotisations',['**Santé, prévoyance, responsabilité civile et multirisque :** paiement mensuel, semestriel ou annuel. Sur la plupart des contrats, le prélèvement a lieu le 5 du mois.','**Décennale :** le paiement trimestriel est également possible, avec un prélèvement le 5, le 10 ou le 15 du mois.'],G],['J’anticipe un incident de paiement',['Écrivez-nous dès que vous prévoyez une difficulté, sans attendre la date du prélèvement.','Un contrat résilié pour non-paiement est difficile à remettre en vigueur : chaque dossier est étudié individuellement par l’assureur.'],O],['Je veux résilier mon contrat',['La résiliation se fait en fin d’année civile, au 31 décembre, avec un préavis de **2 mois** (**1 mois** pour la décennale).'],K],['Je cesse mon activité',['Prévenez-nous par mail et transmettez-nous votre **certificat de radiation**.'],B]];
 for(let i=0;i<6;i++){const ps=[p(s[i][0],14,700,B,{after:3}),...s[i][1].map((t,j)=>p(t,10.5,400,INK,{after:j<s[i][1].length-1?3:0,lh:1.4}))],h=await H(ps,550)+32;box(X,y,L,h,W,{r:24});dot(X+20,y+16,52,s[i][2],''+(i+1),s[i][2]==K?B:W,18);await text(X+96,y+15,550,ps);y+=h+12}}console.log('p11',y);await foot(B);
// 12 agefiph
newPage(G);
y=56;y+=await text(X,y,L,h1('Bénéficiaires de l’Agefiph',W,34))+16;
y+=await card(X,y,L,[p('Grâce à notre partenariat avec l’Agefiph, vous bénéficiez, sous réserve de votre éligibilité, d’une **prise en charge de vos cotisations d’assurance pendant deux ans, hors assurance décennale**.',11.5,400,INK,{after:7}),p('Cette aide a pour objectif de vous permettre de démarrer votre activité dans les meilleures conditions, en bénéficiant d’une protection adaptée, sans que le coût de vos assurances constitue un frein au développement de votre entreprise.',10.5)],{pad:24,top:20})+14;
y+=await card(X,y,L,[p('Deux échéances à ne pas confondre',15,700,B,{after:5}),p('Il est toutefois essentiel de bien comprendre les modalités de cette prise en charge et de distinguer deux échéances, qui ne coïncident pas nécessairement :',10.5)],{pad:24,top:18,h:238})&&0;
await row(X+20,y+112,L-40,14,[{fill:Y,ps:[p('La prise en charge Agefiph',12,700,B,{after:3}),p('Accordée pour une durée de deux ans à compter de votre date d’adhésion.',10.5,400,B)]},{fill:K,ps:[p('Vos contrats d’assurance',12,700,B,{after:3}),p('Ils fonctionnent en année civile, avec une échéance annuelle au 31 décembre.',10.5,400,B)]}],{pad:16,top:12,r:16});y+=252;
{const ps=[p('**Du 15 juin 2024 au 14 juin 2026 :** vos cotisations éligibles sont prises en charge par l’Agefiph.',10.5,400,INK,{after:4}),p('**Du 15 juin 2026 au 31 décembre 2026 :** vos cotisations sont à votre charge.',10.5,400,INK,{after:4}),p('**À compter du 1er janvier 2027 :** vous assumez l’intégralité de vos cotisations annuelles si vous poursuivez vos contrats.',10.5)];
 const hh=await H(ps,L-48),h=hh+176;box(X,y,L,h,W,{r:24});await text(X+24,y+18,L-48,p('Exemple : une adhésion au 15 juin 2024',15,700,B));
 const tl=[[318,G,INK,'2 ans','prise en charge Agefiph','15 juin 2024'],[140,O,INK,'6 mois et demi','à votre charge','15 juin 2026'],[152,B,W,'Chaque année','à votre charge','1er janvier 2027']];let x=X+24;for(const [w,c,k,a,b,dt] of tl){P.el.push({k:'box',x,y:y+56,w,h:58,fill:c,r:14,pad:0,v:'middle',ps:[p(a,11,700,k,{a:'center',lh:1.3}),p(b,10,600,k,{a:'center',lh:1.3})]});await text(x+4,y+118,w,p(dt,10,700,B),{h:20});x+=w+8}
 await text(X+24,y+150,L-48,ps);y+=h+14}
y+=await card(X,y,L,[p('Vous ne souhaitez pas poursuivre après l’aide ?',14,700,Y,{after:5}),p('Si vous ne souhaitez pas supporter le coût de vos assurances à l’issue de la prise en charge Agefiph, vous devrez demander la résiliation de vos contrats à l’échéance annuelle précédant la fin de cette aide, soit, dans notre exemple, au **31 décembre 2025**, en respectant les conditions et délais de résiliation applicables. Vous renoncerez alors à plusieurs mois de protection financés par l’Agefiph.',10.5,400,W)],{fill:B,pad:24,top:18});console.log('p12',y);await foot(INK);
// 13 services
newPage(W,['Local Sécur’ (p. 13) : le livret 2026 cite Alkera comme partenaire, le site internet cite Polyexpert. À vérifier.']);P.bg=K;
await text(X,48,L,h1('Vos services gratuits',B,40));
y=116;y+=await text(X,y,L,h2('Les RDV Experts : des professionnels à votre écoute',B,16))+8;
y+=await text(X,y,L,[p('Entrepreneurs de la Cité met à votre disposition, dans le cadre de sa mission de prévention et d’accompagnement, un dispositif de **rendez-vous individuels et gratuits avec des experts**.',11,400,INK,{after:7}),p('Vous avez des interrogations sur les risques liés à votre activité, votre protection sociale ou la protection juridique de votre entreprise ? Vous pouvez prendre rendez-vous avec un professionnel qui vous apportera des informations et des conseils adaptés à vos besoins, dans trois domaines :',11)])+18;
{const {h}=await row(X,y,L,14,[['Risques professionnels','Les risques professionnels et l’assurance de votre entreprise.',R],['Protection sociale','La protection sociale de l’entrepreneur.',O],['Protection juridique','La protection juridique et la prévention des risques juridiques.',G]].map(([a,b,c])=>({c,ps:[p(a,12,700,B,{after:3}),p(b,10.5)]})),{pad:16,top:32});[R,O,G].forEach((c,i)=>box(X+16+i*((L-28)/3+14),y+18,40,6,c,{r:3}));y+=h}console.log('p13a',y);
y+=20;y+=await text(X,y,L,p('Ces experts mettent bénévolement leurs compétences et leur expérience à votre service, dans une démarche solidaire, confidentielle et sans aucune vocation commerciale.',11,600,B))+16;
box(X,y,L,176,B,{r:28});await text(X+28,y+22,430,[p('Prenez rendez-vous en ligne',17,700,Y,{after:5}),p('Scannez le QR code ou cliquez ici : **prendre rendez-vous**',11,600,W,{link:'https://www.smartagenda.fr/pro/entrepreneursdelacite/rendez-vous/',after:3}),p('Lien aussi disponible sur **www.entrepreneursdelacite.org**',11,400,W,{link:'http://www.entrepreneursdelacite.org',after:6}),p('Un accompagnement tout au long de votre parcours entrepreneurial.',10.5,400,W)]);
box(X+L-164,y+20,136,136,W,{r:16});pic('qr_rdv',X+L-154,y+30,116,116,'QR code de prise de rendez-vous');y+=198;
y+=await text(X,y,L,h2('Et aussi, tout au long de l’année',B,17))+12;
{const c=[[W,'Webinaires',B,[p('Chaque semaine, une thématique : prévention des risques, protection juridique, cyber-risques, garantie décennale, épuisement professionnel… Animés par notre équipe, nos ambassadeurs et nos bénévoles.',10,400,B,{after:4}),p('**Voir le programme**',10.5,600,B,{link:'https://webinaires-edlc.my.canva.site/'})]],[Y,'Local Sécur’',B,[p('Avec Alkera, un expert vient gratuitement, pendant 30 à 45 minutes, contrôler les installations de votre local et repérer les risques éventuels, avant la signature du bail.',10,400,B)]],[R,'Protection juridique',W,[p('Un service gratuit, en partenariat avec CFDP Protection Juridique Indépendante, pour vous accompagner en cas de litige avec un tiers.',10,600,W)]]];
 const {h}=await row(X,y,L,14,c.map(([f,t,k,ps])=>({fill:f,ps:[p(t,12.5,700,k,{after:4}),...ps]})),{pad:16,top:14});y+=h}console.log('p13',y);await foot(B);
// 14 dos
newPage(B);
await text(X,150,L,[p('À bientôt autour',46,700,W,{a:'center',lh:1.15}),p('d’un café !',46,700,Y,{a:'center',lh:1.15})]);
pic('bulle_chat',200,330,140,175);pic('bulle_sourire',430,314,150,188);pic('tasse',130,520,540,282,'Tasse de café EDLC');
box(X,862,L,190,W,{r:28});pic('logo_edlc',X+30,910,290,86,'Logo Entrepreneurs de la Cité');
await text(X+356,890,300,[p('31 place Jules Grandclément',11,400,INK),p('69100 Villeurbanne',11,400,INK,{after:6}),p('04 37 24 52 70',14,700,R,{after:6}),p('contact@entrepreneursdelacite.org',10.5,700,B,{link:'mailto:contact@entrepreneursdelacite.org'}),p('www.entrepreneursdelacite.org',10.5,700,B,{link:'http://www.entrepreneursdelacite.org'})]);
};

const face=f=>`url(data:font/ttf;base64,${fs.readFileSync(__dirname+'/Poppins-'+f+'.ttf').toString('base64')})`;
const css=`@font-face{font-family:P;font-weight:400;src:${face('Regular')}}@font-face{font-family:P;font-weight:600;src:${face('SemiBold')}}@font-face{font-family:P;font-weight:700;src:${face('Bold')}}@page{size:794px 1123px;margin:0}*{margin:0;box-sizing:border-box}body{font-family:P;-webkit-print-color-adjust:exact}b{font-weight:700}a{color:inherit;text-decoration:none}a b{text-decoration:underline}.g{width:796px;height:1123px;position:relative;overflow:hidden;break-after:page}.g:last-child{break-after:auto}.g>*{position:absolute}#m{position:absolute;visibility:hidden}`;
const html=()=>pages.map((g,i)=>`<section class=g id=p${i+1} style="background:#${g.bg}">${g.el.map(e=>e.k=='img'?`<img src="${b64(e.n)}" alt="${e.alt}" style="left:${e.x}px;top:${e.y}px;width:${e.w}px;height:${e.h}px">`:e.rond?`<svg style="left:0;top:0" width=796 height=1123 viewBox="0 0 796 1123"><circle cx=${e.x+e.r} cy=${e.y+e.r} r=${e.r} fill="#${e.fill}"/></svg>`:`<div style="left:${e.x}px;top:${e.y}px;width:${e.w}px;height:${e.h}px;${e.fill?`background:#${e.fill};`:''}border-radius:${e.r||0}px;${e.stroke?`border:2.5px dashed #${e.stroke};`:''}${e.ps?`padding:${e.pt??e.pad}px ${e.pad}px 0;`:''}${e.v?'display:flex;flex-direction:column;justify-content:center;':''}">${(e.ps||[]).map(phtml).join('')}</div>`).join('')}</section>`).join('');

// ---- Word : chaque élément = une forme native ----
const E=v=>Math.round(v*9525),rels=[];let sid=1000;
const wrun=(t,x,b)=>`<w:r><w:rPr>${b==600?'<w:rFonts w:ascii="Poppins SemiBold" w:hAnsi="Poppins SemiBold" w:cs="Poppins SemiBold"/>':'<w:rFonts w:ascii="Poppins" w:hAnsi="Poppins" w:cs="Poppins"/>'}${b==700?'<w:b/>':''}<w:color w:val="${x.c}"/><w:kern w:val="2"/><w:sz w:val="${Math.round(x.s*2)}"/><w:szCs w:val="${Math.round(x.s*2)}"/>${x.link&&!x.link.startsWith('#')&&b==700?'<w:u w:val="single"/>':''}</w:rPr><w:t xml:space="preserve">${esc(t)}</w:t></w:r>`;
const wpar=x=>{let r=x.t.split(/(\*\*.+?\*\*)/).filter(Boolean).map(s=>s.startsWith('**')?wrun(s.slice(2,-2),x,700):wrun(s,x,x.b)).join('');if(x.link){if(x.link[0]=='#')r=`<w:hyperlink w:anchor="${x.link.slice(1)}">${r}</w:hyperlink>`;else{rels.push(x.link);r=`<w:hyperlink r:id="rIdL${rels.length}">${r}</w:hyperlink>`}}
 return `<w:p><w:pPr><w:spacing w:before="0" w:after="${Math.round(x.after*15)}" w:line="${Math.round(x.s*x.lh*20)}" w:lineRule="exact"/><w:jc w:val="${x.a}"/></w:pPr>${r}</w:p>`};
const shape=(e,z)=>{const ins=v=>E(Math.max(0,(v||0)-(e.r||0)*.29289)),w=e.w,slack=e.ps&&!e.fill&&!e.v?14:0,h=e.h+slack,id=sid++,adj=Math.min(50000,Math.round((e.r||0)/Math.min(w,h)*100000));
 return `<w:r><mc:AlternateContent><mc:Choice Requires="wps"><w:drawing><wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="${z}" behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1"><wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:posOffset>${E(e.x)}</wp:posOffset></wp:positionH><wp:positionV relativeFrom="page"><wp:posOffset>${E(e.y)}</wp:posOffset></wp:positionV><wp:extent cx="${E(w)}" cy="${E(h)}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/><wp:docPr id="${id}" name="${e.ps?'Texte':'Forme'} ${id}"/><wp:cNvGraphicFramePr/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"><wps:wsp><wps:cNvSpPr${e.ps?' txBox="1"':''}/><wps:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${E(w)}" cy="${E(h)}"/></a:xfrm><a:prstGeom prst="${e.r?'roundRect':'rect'}"><a:avLst>${e.r?`<a:gd name="adj" fmla="val ${adj}"/>`:''}</a:avLst></a:prstGeom>${e.fill?`<a:solidFill><a:srgbClr val="${e.fill}"/></a:solidFill>`:'<a:noFill/>'}<a:ln${e.stroke?' w="28575"':''}>${e.stroke?`<a:solidFill><a:srgbClr val="${e.stroke}"/></a:solidFill><a:prstDash val="dash"/>`:'<a:noFill/>'}</a:ln></wps:spPr>${e.ps?`<wps:txbx><w:txbxContent>${e.ps.map(wpar).join('')}</w:txbxContent></wps:txbx>`:''}<wps:bodyPr rot="0" vert="horz" wrap="square" lIns="${ins(e.pad)}" tIns="${ins(e.pt??e.pad)}" rIns="${ins(e.pad)}" bIns="0" anchor="${e.v?'ctr':'t'}" anchorCtr="0"><a:noAutofit/></wps:bodyPr></wps:wsp></a:graphicData></a:graphic></wp:anchor></w:drawing></mc:Choice></mc:AlternateContent></w:r>`};
const word=async()=>{let cid=0;const comments=[];
 const kids=pages.map((g,i)=>{const im=g.el.map((e,z)=>[e,z]).filter(([e])=>e.k=='img').map(([e,z])=>new d.ImageRun({type:'png',data:fs.readFileSync(img(e.n)),transformation:{width:e.w,height:e.h},altText:{title:e.alt||'Décor',description:e.alt||'Décor',name:e.alt||'Décor'},floating:{zIndex:(z+2)*10,horizontalPosition:{relative:d.HorizontalPositionRelativeFrom.PAGE,offset:E(e.x)},verticalPosition:{relative:d.VerticalPositionRelativeFrom.PAGE,offset:E(e.y)},wrap:{type:d.TextWrappingType.NONE}}}));
  const cs=g.notes.map(t=>{const id=cid++;comments.push({id,author:'Relecture',initials:'R',date:new Date(),children:[new d.Paragraph({children:[new d.TextRun(t)]})]});return new d.TextRun({children:[new d.CommentReference(id)]})});
  return new d.Paragraph({pageBreakBefore:i>0,spacing:{before:0,after:0,line:20,lineRule:d.LineRuleType.EXACT},children:[new d.Bookmark({id:'p'+(i+1),children:[]}),new d.TextRun(`@@${i}@@`),...im,...cs]})});
 const ttf=f=>fs.readFileSync(`${__dirname}/Poppins-${f}.ttf`);
 const doc=new d.Document({creator:'Entrepreneurs de la Cité',title:'Livret d’accueil – Entrepreneurs de la Cité',fonts:[{name:'Poppins',data:ttf('Regular')},{name:'Poppins SemiBold',data:ttf('SemiBold')},{name:'PoppinsGras',data:ttf('Bold')}],comments:{children:comments},styles:{default:{document:{run:{font:'Poppins',size:22,language:{value:'fr-FR'}}}}},sections:[{properties:{page:{size:{width:11906,height:16838},margin:{top:600,bottom:600,left:900,right:900,header:300,footer:300}}},children:kids}]});
 const JS=require(require.resolve('jszip',{paths:[require.resolve('docx')]})),z=await JS.loadAsync(await d.Packer.toBuffer(doc));
 let x=await z.file('word/document.xml').async('string');
 pages.forEach((g,i)=>{const bg=shape({x:-2,y:-2,w:798,h:1127,fill:g.bg},1);const s=bg+g.el.map((e,k)=>e.k=='box'?shape(e,(k+2)*10):'').join('');const re=new RegExp(`<w:r>(?:(?!</w:r>).)*@@${i}@@</w:t></w:r>`);if(!re.test(x))throw i;x=x.replace(re,()=>s)});
 z.file('word/document.xml',x);
 let r=await z.file('word/_rels/document.xml.rels').async('string');r=r.replace('</Relationships>',rels.map((u,i)=>`<Relationship Id="rIdL${i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="${u}" TargetMode="External"/>`).join('')+'</Relationships>');z.file('word/_rels/document.xml.rels',r);
 // le gras embarqué est rattaché à la famille Poppins
 let f=await z.file('word/fontTable.xml').async('string');const m=f.match(/<w:font w:name="PoppinsGras".*?<\/w:font>/s)[0],em=m.match(/<w:embedRegular[^>]*\/>/)[0].replace('embedRegular','embedBold');f=f.replace(m,'').replace(/(<w:font w:name="Poppins"(?:(?!<\/w:font>).)*<w:embedRegular[^>]*\/>)/s,(a)=>a+em);z.file('word/fontTable.xml',f);
 Object.keys(z.files).filter(n=>z.files[n].dir).forEach(n=>delete z.files[n]);
 fs.writeFileSync(OUT+'.docx',await z.generateAsync({type:'nodebuffer',compression:'DEFLATE'}))};
(async()=>{const br=await chromium.launch();meas=await br.newPage();await meas.setContent(`<style>${css}</style><div id=m></div><i style="font:400 9px P">a</i><i style="font:600 9px P">a</i><i style="font:700 9px P">a</i>`);await meas.evaluate(()=>document.fonts.ready);
 await build();const q=await br.newPage({viewport:{width:794,height:1123}});await q.setContent(`<!doctype html><html lang=fr><title>Livret d’accueil – Entrepreneurs de la Cité</title><style>${css}</style>${html()}`,{waitUntil:'load'});await q.evaluate(()=>document.fonts.ready);
 await q.pdf({path:OUT+'.pdf',preferCSSPageSize:true,printBackground:true,tagged:true});await br.close();execSync(`python3 "${__dirname}/fond_perdu.py" "${OUT}.pdf"`);await word()})();
