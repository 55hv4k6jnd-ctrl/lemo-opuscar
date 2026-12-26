// NGUON THOI GIAN DUY NHAT cua tap 1 (giay tuyet doi, 24 hinh/giay, tong 720 s). Hinh va tieng deu doc tu day.
// [ma, bat dau, dai, boi canh, noi dung]
const S=`
s001|0|5|womb|Man den hong am trong bung me: nhip tim, xa xa hai tieng go + mot tieng chuong (gai truoc dap an)
s002|5|6|hosp|CAN be so sinh trong khan kem: mui trang nho len, hit hit, tai trai bat ra 8.0, tai phai 8.6
s003|11|4|hosp|Mo khoc 11.6; toan phong: me tren giuong om con, bo nhay dung len
s004|15|6|hosp|Bo gio may anh run bay, lui lai tim goc
s005|21|3|hosp|Dut anh 22.5 dung luc bo quay nguoc may
s006|24|4|hosp|Chen: tam anh chup dung cai mui cua bo; me cuoi
s007|28|6|hosp|Hai me con; mui me cham mui trang; be diu lai
s008|34|6|hosp|May day qua cua so hinh trang khuyet: Thap Thoi Gian, bieu tuong De sang
s009|40|7|tower|Nguoi Canh Thap nho be ben bieu tuong De nhin ve benh vien; soi rau bac bay ngang ong kinh 45
s010|47|3|tower|Goc nhin cua ong: mot o cua trang khuyet sang giua thanh pho dem
s011|50|7|yard|TIEU DE tren binh minh Ben Nang
s012|57|6|yard|Bo dat xe dap, me be con di canh, ve toi cong
s013|63|4|yard|CAN banh xe qua go cua 65.0; chuong xe rung 65.2
s014|67|5|yard|CAN ban tay be mo ra, mi mat dong day
s015|72|6|yard|Bo dung hinh, mat tron; nhin chuong roi nhin con
s016|78|8|yard|Bo quan khan kin chuong, that no tai tho 85
s017|86|7|yard|Ngua len: thap chuong nho cua Ben Nang cung tu quan khan 88-91
s018|93|8|yard|Toan san: ca nha ron ren qua san gach, duoi gian muop
s019|101|7|yard|Canh cua ket 103; bo nhin cua, nang canh cua len mo khe
s020|108|8|kitchen|Bon ong ba nhay ra dinh reo; bo SUYT 112; mot manh giay mau roi 114
s021|116|8|kitchen|Goc nhin cua be: bon guong mat cum lai, moi nguoi mot net
s022|124|6|kitchen|Be ngap; ca nha tan chay; TICH 128, TAC 129: moi cai dau quay ve dong ho
s023|130|4|kitchen|CAN dong ho qua lac, tieng tich tac to
s024|134|8|kitchen|Ong noi Khi moc duoi giu qua lac 136; hai tay van danh nhip tau
s025|142|8|kitchen|Ong quay di, duoi keo ca dong ho nghieng theo; bo lao toi do 148
s026|150|6|kitchen|Ong thanh cai gia do dong ho, cuoi tru
s027|156|6|kitchen|Ba noi Cho dap may may; dung chan 159; mot tai van venh
s028|162|8|kitchen|Chiec cuc lan khoi ban, roi cham; tai ba nghe thay; ba hung bang goi kim 168
s029|170|10|kitchen|Ca nha tho phao cung mot nhip; ba xoa cuc nhu xoa dau chau
s030|180|6|yard|Hien nha: chuong gio leng keng; ong ngoai Ga om chat ca chum 184
s031|186|10|yard|Ong phong nguc dinh gay, mo mo 191, sung lai, do mat
s032|196|6|yard|Mot tieng xi nhu bong bay 198; ong gio tam bien ve bat com 200
s033|202|6|kitchen|Tu trong bep nhin ra: chi thay cai muoi va doi tai tron nhap nho qua be cua
s034|208|10|kitchen|Ba ngoai Chuot: muoi dung cach noi mot soi toc 212; nap noi rung; ba ngoi len nap 216
s035|218|8|city|Thanh pho im dan: tau dien di dep bong; dai phun nuoc nin giot
s036|226|14|city|Toan canh Ben Nang im phang phac, chim dung canh; IM LANG HOAN TOAN tu 232
s037|240|8|kitchen|Bep im; me ngoi ghe bap benh be con; bo ron ren bung cai bat di ngang
s038|248|8|kitchen|CAN ban chan bo ne tung vien gach, cuon chi
s039|256|6|kitchen|Bo dung mot chan giua bep, can bang, gan toi noi
s040|262|5|kitchen|OCCC 262.5: cai bung bo
s041|267|9|kitchen|Chuoi anh nhin: ong noi, ba noi, ong ngoai, ba ngoai, roi tat ca nhin bung bo
s042|276|8|kitchen|Bo chi vao cai noi, vao dong ho; oc lan hai dai hon 281
s043|284|10|kitchen|Me nin cuoi, vai rung theo nhip
s044|294|8|kitchen|Mo he mot mat 295; ca nha hoa da
s045|302|10|kitchen|CAN ban tay be: me rung cuoi thi tay tha long
s046|312|10|kitchen|Me ngung cuoi: tay nam lai, mat nhan; me cuoi khe: tay lai mo
s047|322|10|kitchen|Im lang keo dai; moi be run run; bat dau khoc 328
s048|332|13|kitchen|Bon ong ba dien tro cau do khong tieng; be khoc to hon 338
s049|345|8|kitchen|Me nhin gio di lam spa tren ghe; khoa gio lap lanh
s050|353|5|kitchen|Ngon tay me vo tinh go hai nhip len khoa 354.5 354.9; tieng vang dan vao ky uc
s051|358|8|porch|HOI TUONG hoang hon: me bau di lam ve, khoa gio lach cach
s052|366|8|porch|Me go hai nhip 369.0 369.4; ngoai cong chuong xe dap lai 371.5
s053|374|10|porch|Bung me nhuc nhich 376; hai nguoi sung nguoi nhin nhau
s054|384|5|porch|Chieu mua: go-go 385.5, chuong 387
s055|389|5|porch|Gian muop da cao hon: go-go 390.5, chuong 392
s056|394|4|porch|Dem trang: go-go 395.2, chuong 396.6
s057|398|12|porch|Bo ap tai vao bung; con dap trung ma bo 404
s058|410|10|womb|Trong bung am: bong be De nho; go-go 412.5, chuong 415; ban tay mo ra
s059|420|10|kitchen|Tro ve: be van khoc; mat me sang len 426
s060|430|10|kitchen|Me nhin bo qua gian bep; keo gio lai gan
s061|440|10|kitchen|CAN ngon tay me tren khoa; ca nha nin tho; ngung mot nhip
s062|450|6|kitchen|Me go hai nhip 452.0 452.4
s063|456|4|kitchen|Tieng khoc dung 456; mot tai be dong day
s064|460|8|kitchen|Bo hieu y 462; nhin chuong xe quan khan ngoai cua so; chay ra
s065|468|8|yard|Bo thao no tai tho, khan roi 474
s066|476|6|yard|Mot tieng chuong khe 478.0
s067|482|8|kitchen|Be quay mat ve phia tieng chuong; tay mo
s068|490|8|kitchen|Go-go 491.0 491.4, chuong 494.0; be meu mao cuoi
s069|498|7|kitchen|Ba noi dap may khe 499
s070|505|6|kitchen|Ba ngoai cham muoi vao noi 506, thom
s071|511|6|kitchen|Ong noi tha qua lac 512
s072|517|6|yard|Ong ngoai tha chum chuong gio 518
s073|523|9|city|Thanh pho song lai: tau, dai nuoc; thap chuong thao khan 527, boong 529
s074|532|14|kitchen|Be nam ngon tay bo 538
s075|546|14|kitchen|Mi mat khep dan; ngu 556
s076|560|20|kitchen|MOT CU MAY: tu ban tay lui ra ca nha, ca bep, qua cua so
s077|580|25|city|Can bep mo thanh thanh pho: tau chay tren gach, xuong may, ben do
s078|605|17|city|Ben kia hang rao: mai ngoi thanh pho hang xom, moi nha mot anh den
s079|622|23|dome|Cong lon phia xa; xe buyt cho nguoi tan ca qua Ga Tram Cua
s080|645|15|dome|Toan canh Vom Dem, Thap Thoi Gian, bieu tuong De
s081|660|10|tower|Nguoi Canh Thap nghe tieng chuong rat xa, mim cuoi, go hai nhip 667.0 667.4
s082|670|8|kitchen|Buoi toi: bo dat may anh hen gio 674
s083|678|8|kitchen|Bo chay ve cho; me doi tai meo gap bang khan cho bo 683
s084|686|6|kitchen|Goc may anh: ca nha chen vao khung; dut 690.0 dung luc cuoi
s085|692|12|photo|Tam anh gia dinh: lan nay co bo; ben canh la tam anh chup mui
s086|704|8|kitchen|CAN ngon tay bo trong ban tay be; go-go 707 707.4, chuong 709
s087|712|8|photo|Tieu de ket, hen tap 2 "Buoc chan thu ba"
`;
export const FPS=24,DUR=720;
export const SHOTS=S.trim().split('\n').map(l=>{const[id,a,d,set,txt]=l.split('|');return{id,a:+a,d:+d,b:+a+ +d,set,txt}});
// su kien am thanh gan voi hinh: [giay, ten, ghi chu]
export const EV=[
[1.8,'taptap_womb'],[3.4,'ding_womb'],[6.2,'sniff'],[7.1,'sniff'],[8.0,'ear_pop'],[8.6,'ear_pop'],[11.6,'cry_start','den 17.5 roi nho dan den 30'],[12.4,'dad_jump'],[15.6,'camera_fumble'],[22.5,'flash'],[24.3,'photo_slide'],[25.5,'mom_giggle'],[30.5,'nose_boop'],[45.0,'whisker_whoosh'],[50.4,'title_chime'],
[57.5,'bike_wheel_loop','den 65'],[65.0,'wheel_bump'],[65.2,'bike_bell'],[69.5,'baby_stir'],[72.4,'freeze_sting'],[79.0,'cloth_whip'],[80.5,'cloth_wrap'],[82.2,'cloth_wrap'],[83.8,'cloth_wrap'],[85.0,'knot_squeak'],[87.2,'tower_bell_start'],[88.2,'cloth_big'],[90.6,'tower_bell_muffled'],[93.5,'tiptoe_loop','den 100'],[103.0,'door_creak'],[105.5,'door_lift'],
[108.8,'family_inhale'],[110.2,'family_yell_cut','mot phan ba giay roi tat'],[112.0,'shh'],[114.0,'confetti_tick'],[124.6,'baby_yawn'],[126.4,'aww_breath'],[128.0,'TICK'],[129.0,'TOCK'],[130.0,'clock_loop_loud','moi giay den 136'],[136.0,'pendulum_stop'],[138.0,'conduct_chuff','ong lam nhip tau bang tay, tieng rat nho'],[144.5,'clock_drag'],[148.0,'clock_catch'],[151.0,'smug_blip'],
[156.0,'sewing_loop','den 159'],[159.0,'sewing_stop'],[162.6,'button_roll','den 165.5'],[165.5,'button_fall_slow'],[168.0,'button_catch'],[171.0,'group_exhale'],[180.0,'chimes_loop','den 184'],[184.0,'chimes_hug'],[186.5,'chest_inflate'],[191.0,'crow_choke'],[198.0,'balloon_squeak'],[200.0,'sign_pop'],[202.5,'patter_steps','den 208'],[212.0,'ladle_stop'],[213.5,'lid_rattle','den 216'],[216.0,'lid_sit'],
[219.0,'tram_hush'],[223.0,'fountain_hush'],[229.0,'bird_hush'],[232.0,'SILENCE'],[240.5,'tiptoe_soft','den 256'],[251.5,'floor_creak'],[258.0,'wobble'],[262.5,'BELLY'],[268.0,'eye_blip'],[269.6,'eye_blip'],[271.2,'eye_blip'],[272.8,'eye_blip'],[274.6,'eye_blip_all'],[281.0,'BELLY_long'],[285.0,'mom_hold_laugh','den 293'],[295.0,'eye_open_ping'],[303.5,'mom_soft_laugh','den 309'],[317.0,'mom_soft_laugh','den 320'],[325.0,'baby_whimper'],[328.0,'cry_start','den 358, to dan tu 338, mo dan khi vao hoi tuong'],[333.0,'silly_mime','cac tieng dong nho hai huoc den 344'],[348.0,'clasp_glint'],[354.5,'tap'],[354.9,'tap'],
[359.0,'clasp_rattle_walk','den 365'],[369.0,'tap'],[369.4,'tap'],[371.5,'bike_bell'],[376.0,'belly_kick'],[384.0,'rain','den 389'],[385.5,'tap'],[385.9,'tap'],[387.0,'bike_bell'],[390.5,'tap'],[390.9,'tap'],[392.0,'bike_bell'],[395.2,'tap'],[395.6,'tap'],[396.6,'bike_bell'],[404.0,'belly_kick'],[404.3,'dad_oof'],[412.5,'taptap_womb'],[415.0,'ding_womb'],[420.0,'cry_resume','den 456'],[426.0,'realize_shimmer'],[434.0,'bag_drag'],
[452.0,'tap'],[452.4,'tap'],[456.0,'cry_stop'],[457.5,'ear_flick'],[462.0,'dad_gasp'],[465.0,'dad_run'],[469.5,'cloth_wrap'],[474.0,'cloth_drop'],[478.0,'bike_bell_soft'],[485.0,'baby_coo'],[491.0,'tap'],[491.4,'tap'],[494.0,'bike_bell_soft'],[495.5,'baby_coo'],[499.0,'sewing_soft','lap theo nhip nhac den 560'],[506.0,'ladle_tap','lap theo nhip'],[512.0,'clock_release','tich tac theo nhip'],[518.0,'chimes_soft'],[524.0,'tram_go'],[525.5,'fountain_go'],[527.0,'cloth_big'],[529.0,'tower_bell_soft'],[538.0,'finger_grab'],[556.0,'baby_sleep_sigh'],
[590.0,'tram_pass'],[598.0,'boat_oar'],[626.0,'station_far'],[632.0,'bus_pass'],[648.0,'tower_gears'],[664.0,'ding_far'],[667.0,'tap_stone'],[667.4,'tap_stone'],[672.0,'camera_set'],[674.0,'timer_loop','nhanh dan den 690'],[679.0,'dad_run'],[683.0,'cloth_whip'],[687.0,'family_shuffle'],[689.2,'family_laugh'],[690.0,'flash'],[693.0,'photo_slide'],[707.0,'tap'],[707.4,'tap'],[709.0,'bike_bell_soft'],[712.4,'title_chime']];
export const shotAt=t=>SHOTS.find(s=>t>=s.a&&t<s.b)||SHOTS.at(-1);
