// node livret.js sortie.docx — livret d'accueil A4 aux couleurs de la charte EDLC
const fs=require('fs'),d=require('docx'),{Paragraph:P,TextRun:T,Table,TableRow:Row,TableCell:Cell,ImageRun,AlignmentType:Al,WidthType,ShadingType,BorderStyle:BS,VerticalAlign:VA}=d;
const R='EF3F34',O='F89410',Y='FFCB1F',B='26408F',G='36B995',K='F597B8',INK='2B3245',GR='6B7286';
const TI={[R]:'FDECEA',[O]:'FEF1E0',[Y]:'FFF6D6',[B]:'E9ECF5',[G]:'E5F5F0',[K]:'FDEEF3'};
const F='Poppins',S='Poppins SemiBold',WID=9638,img=n=>fs.readFileSync(__dirname+'/images/'+n);
// texte : **gras**, {{n}} = commentaire de relecture n sur le segment qui précède
const notes=[];const note=t=>{notes.push(t);return notes.length-1};
const runs=(s,o={})=>s.split(/(\*\*.+?\*\*)/).filter(Boolean).map(x=>x.startsWith('**')?new T({text:x.slice(2,-2),font:S,...o}):new T({text:x,...o}));
const nb=s=>s.replace(/ ([?!:;»%€])/g,'\u00a0$1').replace(/« /g,'«\u00a0');
const p=(s,o={},r={},c)=>{let ch=typeof s=='string'?runs(nb(s),r):s;if(c!==undefined)ch=[new d.CommentRangeStart(c),...ch,new d.CommentRangeEnd(c),new T({children:[new d.CommentReference(c)]})];return new P({spacing:{after:140,line:290},...o,children:ch})};
const bul=(s,r={},c)=>p(s,{numbering:{reference:'puces',level:0},spacing:{after:80,line:280}},r,c);
const none={style:BS.NONE,size:0,color:'FFFFFF'},nob={top:none,bottom:none,left:none,right:none},gap=c=>({style:BS.SINGLE,size:36,color:c||'FFFFFF'});
const cell=(ch,w,fill,o={})=>new Cell({width:{size:w,type:WidthType.DXA},margins:{top:150,bottom:130,left:200,right:200},verticalAlign:VA.TOP,borders:nob,...(fill?{shading:{type:ShadingType.CLEAR,color:'auto',fill}}:{}),children:ch,...o});
const table=(rows,ws,o={})=>new Table({width:{size:ws.reduce((a,b)=>a+b),type:WidthType.DXA},columnWidths:ws,layout:d.TableLayoutType.FIXED,borders:{...nob,insideHorizontal:none,insideVertical:none},rows:rows.map(r=>new Row({cantSplit:true,...(r.head?{tableHeader:true}:{}),children:r.cells||r})),...o});
const sp=(n=120)=>new P({spacing:{before:0,after:0,line:n,lineRule:d.LineRuleType.EXACT},children:[]});
const pic=(n,w,h,alt)=>new ImageRun({type:'png',data:img(n),transformation:{width:w,height:h},altText:{title:alt,description:alt,name:alt}});
const bas=(n,w,h,alt,x)=>new P({spacing:{before:0,after:0,line:20,lineRule:d.LineRuleType.EXACT},children:[new ImageRun({type:'png',data:img(n),transformation:{width:w,height:h},altText:{title:alt,description:alt,name:alt},floating:{horizontalPosition:{relative:d.HorizontalPositionRelativeFrom.PAGE,offset:x*9525},verticalPosition:{relative:d.VerticalPositionRelativeFrom.PAGE,offset:(1050-h)*9525},behindDocument:true}})]});
let sec=0;
const h1=(t,c)=>{sec++;return[new P({pageBreakBefore:true,spacing:{after:0},children:[new T({text:'0'+sec,font:S,size:40,color:c})]}),
 new P({heading:d.HeadingLevel.HEADING_1,border:{bottom:{style:BS.SINGLE,size:24,color:c,space:8}},children:[new d.Bookmark({id:'s'+sec,children:[new T(nb(t))]})]})]};
const h2=(t,o={},c)=>{const ch=[new T(nb(t))];return new P({heading:d.HeadingLevel.HEADING_2,...o,children:c===undefined?ch:[new d.CommentRangeStart(c),...ch,new d.CommentRangeEnd(c),new T({children:[new d.CommentReference(c)]})]})};
const call=(title,ch,c,o={})=>table([[cell([...(title?[p(title,{spacing:{after:60},keepNext:true},{font:S,color:B,size:22})]:[]),...ch],WID,TI[c],{borders:{...nob,left:{style:BS.SINGLE,size:48,color:c}},margins:{top:160,bottom:120,left:260,right:260},...o})]],[WID]);
// grille de cartes : bord blanc épais = espace entre cartes
const grid=(items,n,f)=>{const w=Math.floor(WID/n),ws=Array(n).fill(w),rows=[];for(let i=0;i<items.length;i+=n)rows.push([...Array(n).keys()].map(j=>{const it=items[i+j];return it?f(it,w,{left:j?gap():none,right:none,top:i?gap():none,bottom:none}):cell([sp()],w)}));return table(rows,ws)};
const small={size:20},cp=(s,c)=>p(s,{spacing:{after:50,line:260}},small,c);

// ---- commentaires de relecture ----
const N={
 val:note('Valeurs reprises du livret d’accueil 2026 (p. 5). J’ai retiré « situation de fragilité » et « vulnérables », dans le même esprit que la remarque du document d’origine.'),
 chi:note('Chiffres repris du livret d’accueil 2026 (p. 5) : à actualiser si besoin.'),
 tab:note('Descriptions et tarifs repris du livret d’accueil 2026 (p. 9). Tarifs à confirmer avant diffusion.'),
 ale:note('Points d’alerte : seuls ceux de la prévoyance étaient rédigés. Les autres viennent de la consigne générale du document (stock, activités, adresse), du livret 2026 et de la FAQ du site. À valider par la gestion.'),
 pre:note('Le document indiquait « 6 mois de reprise d’activité en chaque arrêt ». J’ai compris « entre chaque arrêt ». À valider.'),
 res:note('Préavis issus de la FAQ du site : 2 mois (santé, prévoyance, RC pro, multirisque) et 1 mois (décennale). Les dates du 31 octobre et du 30 novembre en sont déduites. À valider, en particulier pour la santé.'),
 def:note('Définitions rédigées pour ce livret : seuls les trois mots figuraient dans le document. À valider.'),
 sin:note('Texte complété avec la FAQ du site (téléphone, mail, espace adhérent, photos, 5 jours ouvrés). Le délai de 2 jours pour un vol vient d’un mémento de 2021. À valider.'),
 cot:note('Texte complété avec la FAQ du site. À valider.'),
 inc:note('Texte complété : seul le titre figurait dans le document. À valider par la gestion.'),
 ces:note('Texte complété avec la FAQ du site, qui cite le certificat de radiation pour la décennale. À valider pour les autres contrats.'),
 loc:note('Le livret 2026 cite Alkera comme partenaire ; le site internet cite Polyexpert. À vérifier.'),
 par:note('Emplacement réservé au dessin des partenaires, en cours de réalisation.')};

// ---- couverture ----
const cover=[new P({spacing:{before:0,after:1500},children:[pic('logo_edlc.png',230,68,'Logo Entrepreneurs de la Cité'),new ImageRun({type:'png',data:img('a_couverture.png'),transformation:{width:794,height:601},altText:{title:'Illustration',description:'Six entrepreneurs côte à côte',name:'Illustration'},floating:{horizontalPosition:{relative:d.HorizontalPositionRelativeFrom.PAGE,offset:0},verticalPosition:{relative:d.VerticalPositionRelativeFrom.PAGE,offset:(1123-601)*9525},behindDocument:true}})]}),
 new P({heading:d.HeadingLevel.TITLE,children:[new T('Livret')]}),new P({heading:d.HeadingLevel.TITLE,children:[new T({text:'d’accueil',color:R})]}),
 p('Des assurances professionnelles à tarif solidaire',{spacing:{before:160,after:60}},{size:28,color:B,font:S}),
 p('Fondation reconnue d’utilité publique',{},{size:22,color:GR})];

// ---- sommaire ----
const pages=JSON.parse(process.env.PAGES||'[3,5,7,8,9]');
const som=[['Qui sommes-nous ?','Notre mission, notre modèle, nos valeurs et nos chiffres clés',R],['Vos contrats d’assurance','Nos solutions, les points d’alerte, les dates clés et les définitions',B],['À chaque situation, la bonne démarche','Sinistre, cotisations, résiliation, cessation d’activité',O],['Bénéficiaires de l’Agefiph','Comprendre la prise en charge et ses deux échéances',G],['Vos services gratuits','RDV Experts, webinaires, Local Sécur’, protection juridique',K]];
const toc=[new P({spacing:{after:360},children:[new T({text:'Sommaire',font:S,size:56,color:B})]}),
 table(som.map(([a,b,c],i)=>[cell([p('0'+(i+1),{spacing:{after:0}},{font:S,size:40,color:c})],1200,null,{borders:{...nob,bottom:{style:BS.SINGLE,size:6,color:'D9DDE8'}},margins:{top:200,bottom:200,left:0,right:100}}),
  cell([new P({spacing:{after:30},children:[new d.InternalHyperlink({anchor:'s'+(i+1),children:[new T({text:nb(a),font:S,size:26,color:B})]})]}),p(b,{spacing:{after:0}},{size:19,color:GR})],7438,null,{borders:{...nob,bottom:{style:BS.SINGLE,size:6,color:'D9DDE8'}},margins:{top:200,bottom:200,left:0,right:100}}),
  cell([p(''+pages[i],{alignment:Al.RIGHT,spacing:{after:0}},{font:S,size:26,color:B})],1000,null,{verticalAlign:VA.CENTER,borders:{...nob,bottom:{style:BS.SINGLE,size:6,color:'D9DDE8'}},margins:{top:200,bottom:200,left:0,right:0}})]),[1200,7438,1000]),
 sp(500),call('Une question ?',[p('Écrivez-nous de préférence par mail : **contact@entrepreneursdelacite.org**',{spacing:{after:40}})],Y),
 new P({alignment:Al.CENTER,spacing:{before:700,after:0},children:[pic('a_tasse.png',215,112,'Tasse de café avec le symbole EDLC')]})];

// ---- 1 ----
const card=(t,b,c,n)=>(w,bd)=>cell([p(t,{spacing:{after:50},keepNext:true},{font:S,size:23,color:B},n),cp(b)],w,TI[c],{borders:{...bd,top:{style:BS.SINGLE,size:36,color:c}}});
const s1=[...h1('Qui sommes-nous ?',R),
 p('Entrepreneurs de la Cité est une **Fondation reconnue d’utilité publique** qui œuvre en faveur d’une assurance plus inclusive, en permettant à des entrepreneurs accompagnés par un réseau d’aide à la création d’entreprise d’accéder à des solutions de protection adaptées.'),
 h2('Notre mission repose sur trois piliers'),
 grid([card('Prévenir','Sensibiliser les entrepreneurs aux risques liés à leur activité.',R),card('Protéger','Faciliter l’accès à des solutions d’assurance adaptées et accessibles.',B),card('Temporalité','Nous accompagnons les entrepreneurs durant les 4 premières années pour les aider à démarrer. Au bout de 4 ans, ils partent vers le marché classique de l’assurance.',G)],3,(f,w,b)=>f(w,b)),
 h2('La singularité de notre modèle'),
 p('En rejoignant Entrepreneurs de la Cité, vous ne souscrivez pas simplement un contrat d’assurance : vous rejoignez **une Fondation qui inscrit son action dans une démarche sociale et solidaire**.'),
 p('Notre vocation n’est pas de générer du profit, mais de permettre aux entrepreneurs accompagnés de protéger leur activité professionnelle et leur personne, en leur donnant accès à des solutions d’assurance à des tarifs de **20 à 50 % inférieurs à ceux du marché traditionnel**.'),
 call('Où va votre cotisation ?',[p('Cette accessibilité est rendue possible grâce à un modèle économique singulier : nos frais de gestion et de fonctionnement sont financés principalement par du mécénat privé. Ainsi, votre cotisation ne contribue pas au financement du fonctionnement de notre Fondation, mais correspond à la prime d’assurance reversée à l’assureur pour couvrir les risques et indemniser les sinistres.',{spacing:{after:40,line:280}})],R),
 bas('a_groupe.png',340,140,'Six entrepreneurs côte à côte',227),
 h2('Une structure à taille humaine',{pageBreakBefore:true}),
 p('Nous sommes une structure à taille humaine, qui privilégie la proximité et la qualité de la relation avec ses adhérents. **Chez Entrepreneurs de la Cité, vous n’êtes pas simplement un numéro de contrat.**'),
 p('Ce modèle implique toutefois certaines particularités dans notre organisation. Nous disposons d’une équipe restreinte et, contrairement aux acteurs traditionnels de l’assurance, nous ne bénéficions pas d’un réseau d’agences réparties sur l’ensemble du territoire.'),
 p('C’est pourquoi nous avons souhaité organiser ce rendez-vous d’accueil : pour vous permettre de mieux comprendre notre fonctionnement, vous donner toutes les clés pour faciliter nos échanges et vous faire découvrir l’ensemble des services et des ressources que nous mettons à votre disposition.'),
 h2('Nos valeurs',{},N.val),
 grid([card('Optimistes','Nous sommes convaincus que chacun peut trouver sa place dans une économie plus inclusive, plus juste, plus solidaire.',Y),card('Solidaires','Nous accompagnons celles et ceux qui créent leur emploi en empruntant la voie audacieuse de la création d’entreprise.',R),card('Engagés','Nous fédérons les acteurs de l’entrepreneuriat et de l’assurance qui partagent nos valeurs et convictions.',B),card('Idéalistes','Nous croyons en un monde qui ne laisse personne en dehors du cercle de la protection.',G)],2,(f,w,b)=>f(w,b)),
 h2('Nos chiffres clés',{},N.chi),
 grid([['19','ans d’expérience',R],['11 741','assurés depuis 2007',B],['+ de 300','activités couvertes',O],['89 %','de taux de survie post-sinistre',G],['11','salariés',R],['15','ambassadeurs',B]],3,([a,b,c],w,bd)=>cell([p(a,{alignment:Al.CENTER,spacing:{before:120,after:20,line:264}},{font:S,size:36,color:c==O?'C76F00':c==G?'1F8468':c}),p(b,{alignment:Al.CENTER,spacing:{after:0,line:240}},{size:19})],w,'F4F6FA',{borders:bd,margins:{top:160,bottom:170,left:80,right:80}})),
 sp(200),
 table([[cell([p('Nos partenaires',{alignment:Al.CENTER,spacing:{before:480,after:30}},{font:S,size:22,color:B},N.par),p('Emplacement réservé au dessin des partenaires EDLC',{alignment:Al.CENTER,spacing:{after:480}},{size:18,color:GR})],WID,null,{borders:Object.fromEntries(['top','bottom','left','right'].map(k=>[k,{style:BS.DASHED,size:12,color:'A9B3CF'}]))})]],[WID])];

// ---- 2 ----
const bd2={...nob,bottom:{style:BS.SINGLE,size:6,color:'D9DDE8'}},wt=[2350,4238,3050];
const sol=(c,t,prix,desc,al,n)=>[cell([p(t,{spacing:{after:50,line:250}},{font:S,size:20,color:B}),...(prix?[p(prix,{spacing:{after:0,line:240}},{size:17,color:GR})]:[])],wt[0],null,{borders:{...bd2,left:{style:BS.SINGLE,size:36,color:c}},margins:{top:130,bottom:110,left:160,right:120}}),
 cell(desc.map(x=>p(x,{spacing:{after:50,line:250}},{size:19})),wt[1],null,{borders:bd2,margins:{top:130,bottom:90,left:120,right:160}}),
 cell(al.map((x,i)=>p(x,{spacing:{after:50,line:250}},{size:19},i==0?n:undefined)),wt[2],TI[Y],{borders:bd2,margins:{top:130,bottom:90,left:160,right:120}})];
const hd=(a,i,n)=>cell([p(a,{spacing:{after:0}},{font:S,size:19,color:'FFFFFF'},n)],wt[i],B,{margins:{top:110,bottom:110,left:160,right:120}});
const head=(n1,n2)=>({head:true,cells:[hd('Solution',0,n1),hd('À quoi sert-elle ?',1),hd('Points d’alerte',2,n2)]});
const date=(ico,t,b,c,n)=>(w,bd)=>cell([p(t,{spacing:{after:50}},{font:S,size:22,color:B},n),cp(b)],w,TI[c],{borders:bd});
const s2=[...h1('Vos contrats d’assurance',B),
 call('Le bon réflexe : prévenez-nous de tout changement',[p('Montant de votre stock, changement ou ajout d’activité, changement d’adresse : signalez-le-nous sans attendre, pour que votre contrat reste adapté à votre situation.',{spacing:{after:40}})],R),
 h2('Assurer votre activité'),
 table([head(N.tab,N.ale),
  sol(R,'Responsabilité civile professionnelle','Entre 9 € et 16,50 € par mois',['Elle vous couvre en cas d’erreur professionnelle, de retard dans la livraison de la prestation, de négligence ou d’omission, de défaut de conseil.'],['Déclarez toutes vos activités, y compris celles que vous ajoutez en cours de contrat.']),
  sol(R,'Multirisque professionnelle','À domicile : entre 8,50 € et 13 € par mois. Avec local : entre 16 € et 24 € par mois',['**À domicile :** le contenu professionnel est couvert en cas de vol et vandalisme, dégât des eaux, incendie.','**Avec local :** local, matériel et marchandises sont protégés en cas de tempête, catastrophe naturelle, vol et vandalisme, dégât des eaux, incendie, perte de denrées périssables et marchandises transportées, bris de vitres (vitrines, enseignes).'],['Prévenez-nous si le montant de votre stock change.','Signalez tout changement d’adresse.']),
  sol(R,'Responsabilité civile décennale','Pour les entrepreneurs du bâtiment. Sur devis, à partir de 56 € par mois',['Elle couvre les dommages matériels et corporels dont vous êtes responsable en cours de chantier, les dommages à l’ouvrage pendant les travaux et après les travaux (garantie décennale), ainsi que la défense pénale et recours.'],['Elle est obligatoire pour pouvoir faire un chantier.','Signalez tout ajout d’activité.','Préavis de résiliation : 1 mois.'])],wt),
 bas('a_conseillere.png',220,175,'Conseillère avec un dossier',498),
 h2('Assurer vos revenus et votre santé',{pageBreakBefore:true}),
 table([head(),
  sol(G,'Prévoyance','Incapacité temporaire totale de travail. 14,50 € par mois',['Une indemnité journalière de 30 € pendant 90 jours (dont la franchise de 10 jours) est versée en cas d’arrêt de travail suite à un arrêt maladie, un accident ou une hospitalisation.','Le versement est possible dès la 1re année d’activité, quels que soient vos revenus.'],['**10 jours** de franchise.','**6 mois** de reprise d’activité entre chaque arrêt.'],N.pre),
  sol(G,'Complémentaire santé','35 € par mois par adulte, à partir de 21 € par enfant',['Une mutuelle « 100 % santé » : panier optique et dentaire de base avec un reste à charge de 0 €, et tiers payant.','Le même tarif à 18 ou à 65 ans, et la gratuité à partir du troisième enfant.'],['Préavis de résiliation : 2 mois avant la fin de l’année.'])],wt),
 h2('Des services inclus, sans supplément'),
 table([head(),
  sol(O,'Protection juridique','Gratuite',['Un accompagnement en cas de litige avec un tiers, en partenariat avec CFDP.'],['Service ouvert à tous nos adhérents.']),
  sol(O,'Local Sécur’','Gratuit',['La visite d’un expert, de 30 à 45 minutes, pour contrôler les installations de votre local et vous alerter sur les risques éventuels.'],['À demander **avant** la signature du bail.'])],wt),
 h2('Les dates clés',{},N.res),
 grid([date('', '31 octobre','Date limite pour demander la résiliation de vos contrats santé, prévoyance, responsabilité civile et multirisque professionnelles (2 mois de préavis).',O),date('','30 novembre','Date limite pour demander la résiliation de votre contrat décennale (1 mois de préavis).',K),date('','31 décembre','Échéance annuelle de tous vos contrats, qui fonctionnent en année civile.',R)],3,(f,w,b)=>f(w,b)),
 h2('Quelques définitions',{},N.def),
 p('**Franchise :** la part qui reste à votre charge en cas de sinistre. Elle s’exprime en euros ou, pour un arrêt de travail, en jours non indemnisés.',{spacing:{after:90,line:280}}),
 p('**Exclusion :** une situation, un dommage ou une activité que votre contrat ne couvre pas.',{spacing:{after:90,line:280}}),
 p('**Plafond de garantie :** le montant maximum que l’assureur peut vous verser pour une garantie.',{spacing:{after:0,line:280}})];

// ---- 3 ----
const step=(n,t,items,c,cm)=>[cell([p(''+n,{alignment:Al.CENTER,spacing:{after:0}},{font:S,size:34,color:c==O?'C76F00':c})],900,TI[c],{verticalAlign:VA.CENTER,borders:{...nob,bottom:gap()},margins:{top:80,bottom:80,left:60,right:60}}),
 cell([p(t,{spacing:{after:50},keepNext:true},{font:S,size:22,color:B},cm),...items.map(x=>p(x,{spacing:{after:40,line:265}},{size:20}))],8738,'F7F8FB',{borders:{...nob,bottom:gap()},margins:{top:140,bottom:110,left:240,right:220}})];
const s3=[...h1('À chaque situation, la bonne démarche',O),
 p('**La qualité de votre protection dépend de la qualité des informations que vous nous transmettez et du respect des délais.**'),
 table([
  step(1,'Contacter Entrepreneurs de la Cité',['Privilégiez les échanges par mail : **contact@entrepreneursdelacite.org**','Par téléphone : 04 37 24 52 70'],B),
  step(2,'Déclarer un sinistre',['Déclarez-le par mail, par téléphone ou depuis votre espace adhérent, dans les **5 jours ouvrés** après en avoir eu connaissance (**2 jours ouvrés en cas de vol**, avec un dépôt de plainte).','Prenez tout de suite des photos : elles aideront au traitement de votre demande.'],R,N.sin),
  step(3,'Régler ses cotisations',['**Santé, prévoyance, responsabilité civile et multirisque :** paiement mensuel, semestriel ou annuel.','**Décennale :** le paiement trimestriel est également possible, avec un prélèvement le 5, le 10 ou le 15 du mois.','Sur la plupart des contrats, le prélèvement a lieu le 5 du mois.'],G,N.cot),
  step(4,'J’anticipe un incident de paiement',['Écrivez-nous dès que vous prévoyez une difficulté, sans attendre la date du prélèvement.','Un contrat résilié pour non-paiement est difficile à remettre en vigueur : chaque dossier est étudié individuellement par l’assureur.'],O,N.inc),
  step(5,'Je veux résilier mon contrat',['La résiliation se fait en fin d’année civile, au 31 décembre, avec un préavis de **2 mois** (**1 mois** pour la décennale).'],B),
  step(6,'Je cesse mon activité',['Prévenez-nous par mail et transmettez-nous votre **certificat de radiation**.'],R,N.ces)],[900,8738])];

// ---- 4 ----
const tl=[[4900,G,'FFFFFF','2 ans','Prise en charge Agefiph'],[2100,O,INK,'6 mois et demi','À votre charge'],[2638,R,'FFFFFF','Année complète','À votre charge']];
const s4=[...h1('Bénéficiaires du dispositif Agefiph',G),
 p('Grâce à notre partenariat avec l’Agefiph, vous bénéficiez, sous réserve de votre éligibilité, d’une **prise en charge de vos cotisations d’assurance pendant deux ans, hors assurance décennale**.'),
 p('Cette aide a pour objectif de vous permettre de démarrer votre activité dans les meilleures conditions, en bénéficiant d’une protection adaptée, sans que le coût de vos assurances constitue un frein au développement de votre entreprise.'),
 h2('Deux échéances à ne pas confondre'),
 p('Il est toutefois essentiel de bien comprendre les modalités de cette prise en charge et de distinguer deux échéances :'),
 grid([card('La prise en charge Agefiph','Accordée pour une durée de deux ans à compter de votre date d’adhésion.',G),card('Vos contrats d’assurance','Ils fonctionnent en année civile, avec une échéance annuelle au 31 décembre.',B)],2,(f,w,b)=>f(w,b)),
 sp(140),p('Ces deux échéances ne coïncident donc pas nécessairement.'),
 h2('Prenons un exemple concret : une adhésion au 15 juin 2024'),
 table([tl.map(([w,c,k,a,b])=>cell([p(a,{alignment:Al.CENTER,spacing:{after:0,line:240}},{font:S,size:20,color:k}),p(b,{alignment:Al.CENTER,spacing:{after:0,line:240}},{size:16,color:k})],w,c==R?B:c==G?'1F8468':c,{verticalAlign:VA.CENTER,margins:{top:120,bottom:120,left:60,right:60},borders:{...nob,right:gap()}})),
  [['15 juin 2024','au 14 juin 2026'],['15 juin 2026','au 31 déc. 2026'],['À compter du','1er janvier 2027']].map((x,i)=>cell(x.map(y=>p(y,{alignment:Al.CENTER,spacing:{after:0,line:240}},{size:17,color:GR})),tl[i][0],null,{margins:{top:80,bottom:40,left:40,right:40}}))],tl.map(x=>x[0])),
 sp(180),
 bul('**Du 15 juin 2024 au 14 juin 2026 :** vos cotisations éligibles sont prises en charge par l’Agefiph.'),
 bul('**Du 15 juin 2026 au 31 décembre 2026 :** vos cotisations sont à votre charge.'),
 bul('**À compter du 1er janvier 2027 :** vous assumez l’intégralité de vos cotisations annuelles si vous poursuivez vos contrats.'),
 sp(120),
 call('Vous ne souhaitez pas poursuivre après l’aide ?',[p('Si vous ne souhaitez pas supporter le coût de vos assurances à l’issue de la prise en charge Agefiph, vous devrez demander la résiliation de vos contrats à l’échéance annuelle précédant la fin de cette aide, soit, dans notre exemple, au **31 décembre 2025**, en respectant les conditions et délais de résiliation applicables. Vous renoncerez alors à plusieurs mois de protection financés par l’Agefiph.',{spacing:{after:40,line:280}})],O)];

// ---- 5 ----
const link=(t,u,o={})=>new d.ExternalHyperlink({link:u,children:[new T({text:t,font:S,color:B,underline:{},...o})]});
const s5=[...h1('Vos services gratuits',K),
 h2('Les RDV Experts : des professionnels à votre écoute'),
 p('Dans le cadre de sa mission de prévention et d’accompagnement, Entrepreneurs de la Cité met à votre disposition un dispositif de **rendez-vous individuels et gratuits avec des experts**.'),
 p('Vous avez des interrogations sur les risques liés à votre activité, votre protection sociale ou la protection juridique de votre entreprise ? Vous pouvez prendre rendez-vous avec un professionnel qui vous apportera des informations et des conseils adaptés à vos besoins.'),
 p('Trois domaines d’expertise vous sont proposés :',{spacing:{after:80},keepNext:true}),
 grid([['Risques professionnels','Les risques professionnels et l’assurance de votre entreprise.',R],['Protection sociale','La protection sociale de l’entrepreneur.',G],['Protection juridique','La protection juridique et la prévention des risques juridiques.',B]].map(x=>card(...x)),3,(f,w,b)=>f(w,b)),
 sp(160),
 p('Ces experts mettent bénévolement leurs compétences et leur expérience à votre service, dans une démarche solidaire, confidentielle et sans aucune vocation commerciale.'),
 table([[cell([p('Prenez rendez-vous en ligne',{spacing:{after:60}},{font:S,size:24,color:B}),
   new P({spacing:{after:60,line:270},children:[...runs('Scannez le QR code ou cliquez ici : ',small),link('prendre rendez-vous',"https://www.smartagenda.fr/pro/entrepreneursdelacite/rendez-vous/",small),...runs('. Le lien est aussi disponible sur ',small),link('www.entrepreneursdelacite.org','http://www.entrepreneursdelacite.org',small),...runs('.',small)]}),
   cp('Ce dispositif vous permet de bénéficier d’un accompagnement tout au long de votre parcours entrepreneurial.')],7438,TI[K],{verticalAlign:VA.CENTER,margins:{top:160,bottom:140,left:260,right:200}}),
  cell([new P({alignment:Al.CENTER,spacing:{after:0},children:[pic('qr_rdv.png',104,104,'QR code de prise de rendez-vous')]})],2200,TI[K],{verticalAlign:VA.CENTER,margins:{top:140,bottom:140,left:80,right:160}})]],[7438,2200]),
 h2('Et aussi, tout au long de l’année'),
 table([['Webinaires','Chaque semaine, une thématique différente : prévention des risques, protection juridique, cyber-risques, garantie décennale, épuisement professionnel… Ils sont animés par notre équipe, nos ambassadeurs et nos bénévoles.',O,['Voir le programme','https://webinaires-edlc.my.canva.site/']],['Local Sécur’','Avec Alkera, bénéficiez gratuitement d’une visite d’expert de 30 à 45 minutes pour contrôler les installations de votre local et repérer les risques éventuels avant la signature du bail.',R,,N.loc],['Protection juridique','Un service gratuit, en partenariat avec CFDP Protection Juridique Indépendante, pour vous accompagner en cas de litige avec un tiers.',B]].map(([t,b,c,l,n])=>[
  cell([p(t,{spacing:{after:0}},{font:S,size:21,color:B},n)],2500,null,{borders:{...bd2,left:{style:BS.SINGLE,size:36,color:c}},margins:{top:130,bottom:110,left:180,right:100}}),
  cell([cp(b),...(l?[new P({spacing:{after:40},children:[link(l[0],l[1],small)]})]:[])],7138,null,{borders:bd2,margins:{top:130,bottom:80,left:120,right:60}})]),[2500,7138])];

// ---- dos ----
const dos=[new P({alignment:Al.CENTER,spacing:{before:2600,after:500},children:[pic('logo_edlc.png',330,98,'Logo Entrepreneurs de la Cité')]}),
 ...[['À bientôt autour d’un café !',{font:S,size:32,color:B}],['31 place Jules Grandclément, 69100 Villeurbanne',{}],['04 37 24 52 70',{}],['contact@entrepreneursdelacite.org',{font:S}],['www.entrepreneursdelacite.org',{font:S}]].map(([t,r],i)=>p(t,{alignment:Al.CENTER,spacing:{after:i?70:260}},r)),
 new P({children:[new ImageRun({type:'png',data:img('a_couverture.png'),transformation:{width:794,height:601},altText:{title:'Illustration',description:'Six entrepreneurs côte à côte',name:'Illustration'},floating:{horizontalPosition:{relative:d.HorizontalPositionRelativeFrom.PAGE,offset:0},verticalPosition:{relative:d.VerticalPositionRelativeFrom.PAGE,offset:(1123-601)*9525},behindDocument:true}})]})];

const hs=(size,before,after,color=B)=>({run:{font:S,size,color,bold:false},paragraph:{spacing:{before,after},keepNext:true}});
const page={size:{width:11906,height:16838},margin:{top:1134,bottom:1134,left:1134,right:1134,header:560,footer:480}};
const foot=new d.Footer({children:[new P({border:{top:{style:BS.SINGLE,size:4,color:'D9DDE8',space:8}},tabStops:[{type:d.TabStopType.RIGHT,position:WID}],children:[new T({text:'Entrepreneurs de la Cité  |  Livret d’accueil',size:16,color:GR}),new T({children:['\t',d.PageNumber.CURRENT],size:18,font:S,color:B})]})]});
const none0=new d.Footer({children:[new P({children:[]})]});
const doc=new d.Document({creator:'Entrepreneurs de la Cité',title:'Livret d’accueil – Entrepreneurs de la Cité',language:{value:'fr-FR'},
 fonts:[{name:F,data:fs.readFileSync(__dirname+'/Poppins-Regular.ttf')},{name:S,data:fs.readFileSync(__dirname+'/Poppins-SemiBold.ttf')}],
 comments:{children:notes.map((t,id)=>({id,author:'Relecture',initials:'R',date:new Date(),children:[new P({children:[new T(t)]})]}))},
 styles:{default:{document:{run:{font:F,size:22,color:INK,language:{value:'fr-FR'}}},title:hs(112,0,0),heading1:hs(42,0,280),heading2:hs(28,300,130)}},
 numbering:{config:[{reference:'puces',levels:[{level:0,format:d.LevelFormat.BULLET,text:'•',alignment:Al.LEFT,style:{run:{color:R},paragraph:{indent:{left:360,hanging:260}}}}]}]},
 sections:[{properties:{page},footers:{default:none0},children:cover},{properties:{page,type:d.SectionType.NEXT_PAGE},footers:{default:foot},children:[...toc,...s1,...s2,...s3,...s4,...s5]},{properties:{page,type:d.SectionType.NEXT_PAGE},footers:{default:none0},children:dos}]});
d.Packer.toBuffer(doc).then(b=>fs.writeFileSync(process.argv[2],b));
