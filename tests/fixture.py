"""Snapshot of the relevant sandbox records plus look-alikes, used by the fake server."""
B, H, C, J, M = ("0015QAPLGS3FVYEEEM", "001FJZYHR7MLFMNPLL", "001FWSQ30SFW6S7604", "001DAAUWV2J3SHQJ34", "001YRHHXQ5HJ0TCL2U")
PARENTS = {B: "Bellhaven Senior Living", H: "Harborview Care Group", C: "Cedar Trail Communities",
           J: "Juniper Point Healthcare", M: "Millstone Health Partners"}
S, A, Y = "Skilled Nursing", "Assisted Living", "Memory Care"
# id, name, street, city, state, zip, care, phone, parent, revenue, AR
ROWS = [
("0015D74ZLRY810RGY5","Amberly Manor","918 S Nevada Ave","Colorado Springs","CO","80903",A,"(734) 358-9267",J,0,0),
("0010KJFP601YNTZVDA","Arbors at Bellhaven Dayton","2210 Salem Ave","Dayton","OH","45406",Y,"(216) 659-9837",B,0,0),
("00116ETS45BL7DTQP7","Bellhaven Care Center of Alliance","1785 Freshley Ave","Alliance","OH","44601",S,"(734) 358-4538",B,0,0),
("0011D2P3CWSHMF81C8","Bellhaven Court of Altoona","1125 Logan Boulevard","Altoona","PA","16602",A,"(517) 573-9493",B,61000,0),
("001LGFPBJY4N9MB6KL","Bellhaven Crossings of Lima","3115 N Cole St","Lima","OH","45801",A,"(734) 872-9575",H,47000,0),
("001U1750VLVJAGG1S5","Bellhaven Gardens of Monroe","750 Stewart Rd","Monroe","MI","48162",A,"(814) 291-2902",B,0,0),
("001RJ0D7Z5MAZN5HX5","Bellhaven Health Care Center of Ashland","1631 Claremont Ave","Ashland","OH","44805",S,"(734) 319-7813",B,0,0),
("001UKEFGADQ8YCZ4YM","Bellhaven Meadows of Findlay","1800 N Blanchard St","Findlay","OH","45840",A,"(330) 975-2492","",22000,0),
("001TZCSTBZFM6K5BGN","Bellhaven Rehab and Nursing of Grove City","3985 Broadway","Grove City","OH","43123",S,"(614) 555-7729",B,0,0),
("001CVBBCSDM7YHN220","Bellhaven Shores of Erie","4930 W Lake Rd","Erie","PA","16505",A,"(419) 495-1741",B,0,0),
("0019Y4J61ZBG4R00CD","Bellhaven Terrace of Akron","55 Ridgewood Ave","Akron","OH","44313",A,"(260) 899-4605",B,101000,9000),
("0014DHACE6WQU3RMM5","Bellhaven Woods of Toledo","4850 Northwest Sylvania Avenue","Toledo","OH","43623",Y,"(734) 388-8242",B,54000,0),
("001NXP9X46CWEPSLSV","Bellhaven of Ashtabula","PO Box 517","Ashtabula","OH","44004",S,"(260) 440-4975",B,0,0),
("0016PVXH4B25HWR7QE","Bellhaven of Coldwater","90 N Michigan Ave","Coldwater","MI","49036",A,"(814) 581-1138",B,0,0),
("001R4PXTUD9R6FNN8V","Bellhaven of Defiance","700 Carpenter Road","Defiance","OH","43512",S,"(231) 238-4862",B,66000,9500),
("001JQER1RMYKNRLNME","Bellhaven of Goshen","1610 College Avenue","Goshen","IN","46526",A,"(517) 409-8156",B,121000,0),
("001NSHWKQD0YJLPQ20","Bellhaven of Kalamazoo","3222 Gull Road","Kalamazoo","MI","49048",S,"(231) 460-1964",B,0,0),
("001L3LGR6W69J8DYYV","Bellhaven of Maplewood","210 Orchard Ln","Maplewood","OH","44280",A,"(614) 250-9447",B,0,0),
("001A34WFSUYHCRBLFT","Bellhaven of Marietta","805 Colegate Drive","Marietta","OH","45750",S,"(419) 353-5019",C,51250,3800),
("0015L38R1Z5947ZZP7","Bellhaven of Marion","199 Barks Road West","Marion","OH","43302",S,"(330) 314-3109",B,87000,0),
("001KC1NG7EZDEKKA3T","Bellhaven of Meadville","341 Chestnut Street","Meadville","PA","16335",S,"(419) 848-5389",B,87000,1000),
("001AQGPZ5G5VRES536","Bellhaven of New Carlisle","875 Elm St","New Carlisle","OH","45344",S,"(614) 900-2177",B,156000,0),
("001EGU7BMJ942ZTRE6","Bellhaven of Owosso","1120 W Main St","Owosso","MI","48867",A,"(734) 503-1363",B,0,0),
("001QU150PM4Z15UA71","Bellhaven of Owosso","1120 West Main Street","Owosso","MI","48867",A,"(330) 383-5991",B,0,0),
("001UELXDAKFRKB8932","Bellhaven of Port Clinton","1420 Harbor Point Dr","Port Clinton","OH","43452",S,"(614) 512-8712",B,0,0),
("001CF3LDWVRGL09P4F","Bellhaven of Portsmouth","2222 Gallia St","Portsmouth","OH","45626",S,"(330) 431-2495",B,0,0),
("001MVVAPY6U5TVYRC4","Bellhaven of Saline","980 West Michigan Avenue","Saline","MI","48176",S,"(614) 868-2766",B,0,0),
("001SXSF4ELF0Z2LGDM","Bellhaven of Sandusky","2715 Columbus Ave","Sandusky","OH","44870",S,"(260) 212-1086",B,130000,5200),
("00191H7JR16471SZ34","Bellhaven of Sycamore Ridge","7420 Sycamore Ridge Dr","Miamisburg","OH","45342",A,"(419) 982-7764",B,0,0),
("001U6RW32TY0WSXZZB","Bellhaven of Tiffin","45 St Lawrence Dr","Tiffin","OH","44883",S,"(614) 829-9278",C,84000,12400),
("001W5G121A7SMRP58M","Bellhaven of Wooster","2301 Cleveland Rd","Wooster","OH","44691",S,"(517) 712-7557",B,25000,0),
("0011AB44D05WLA9HTX","Cedar Trail of Monroe","750 Stewart Road","Monroe","MI","48162",A,"(216) 748-7799",C,0,0),
("001H1JMVZWP46D5VUF","Cedar Trail of Zanesville","2680 Maple Avenue","Zanesville","OH","43701",S,"(517) 817-8191",C,0,0),
("0013NUZQHQUEZ8DXEG","Chesterton Senior Commons","1250 Northwest Franklin St","Chesterton","IN","46304",S,"(216) 551-3978",B,0,0),
("001JD2MWRA74LTSN24","Harborview Nursing & Rehab of Port Clinton","1420 Harbor Point Drive","Port Clinton","OH","43452",S,"(216) 314-1338",H,0,0),
("001BLYF02K97SZLZHH","Harborview Shores of Erie","4930 West Lake Road","Erie","PA","16505",A,"(517) 775-8456",H,0,0),
("001WR41PYNWXCAE2X4","Kettering Care Centre","3313 Wilmington Pike","Kettering","OH","45429",S,"(419) 600-2603",H,0,0),
("0016KTS1UAWBRXS09J","Kettering Nursing & Rehabilitation","3313 Wilmington Pike","Kettering","OH","45429",S,"(216) 345-3441","",0,0),
("001B7XZAA3AFALS9GP","Kettering Senior Campus","3313 Wilmington Pk","Kettering","OH","45429",S,"(517) 646-8751",C,0,0),
("0019M1Z45PGV2DJ971","Maplewood Senior Care Center","431 Main St","Maplewood","OH","44280",S,"(614) 773-5688",J,0,0),
("0017JP8Z1UQ763BVK3","Millstone Care of Sandusky","2715 Columbus Ave","Sandusky","OH","44870",S,"(614) 307-3608",M,0,0),
("00159PL81N38KM4FHM","Monroe Gardens Care Center","750 Stewart Rd","Monroe","MI","48162",A,"(330) 501-4496",H,0,0),
("001RJU1X4NBWC1Q0G7","Riverbend Manor Care Center","150 River St","Chagrin Falls","OH","44022",A,"(517) 457-9548",B,0,0),
("0017MN2JYAJBDS8WQZ","Sunny Acres Retirement Home","8060 Willow Creek Lane","Portage","MI","49024",Y,"(216) 898-7925",B,0,0),
("001GNU41AVXZRLLJ9P","Union Square Senior Living","240 Market St","New Albany","OH","43054",A,"(260) 782-4620",J,0,0),
]
CONTACTS = {"001EGU7BMJ942ZTRE6":"Gloria Lambert","001QU150PM4Z15UA71":"Tricia Lindqvist","001NXP9X46CWEPSLSV":"Ned Green",
 "001H1JMVZWP46D5VUF":"Dale Amato","001RJU1X4NBWC1Q0G7":"Dale Mabry","0013NUZQHQUEZ8DXEG":"Karen Reyes",
 "001GNU41AVXZRLLJ9P":"Dale Croft","0015D74ZLRY810RGY5":"Ned Duval","001UKEFGADQ8YCZ4YM":"Sam Pruitt"}
R, AL, MS = "Short-Term Rehabilitation & Nursing", "Assisted Living", "Memory Support"
SITE = """Bellhaven Meadows of Findlay;1800 N Blanchard St;Findlay, OH 45840;AL|MS;Sam Pruitt;(231) 533-2969
Bellhaven of Maplewood;210 Orchard Lane;Maplewood, OH 44280;AL;Nadia Duval;(614) 250-9447
Bellhaven of New Carlisle;875 Elm Street;New Carlisle, OH 45344;R;Elaine Novak;(614) 900-2177
Bellhaven of Wooster;2301 Cleveland Road;Wooster, OH 44691;R;Lorna Sorensen;(517) 712-7557
Bellhaven Terrace of Akron;55 Ridgewood Avenue;Akron, OH 44313;AL;Chris Lindqvist;(260) 899-4605
Bellhaven of Saline;980 W Michigan Ave;Saline, MI 48176;R;Dale Green;(614) 868-2766
Bellhaven of Goshen;1610 College Ave;Goshen, IN 46526;AL;Tanya Castellano;(330) 405-6040
Bellhaven of Meadville;341 Chestnut St;Meadville, PA 16335;R;Chris Pike;(419) 848-5389
Bellhaven of Defiance;700 Carpenter Rd;Defiance, OH 43512;R;Victor Barros;(330) 691-2711
Bellhaven Woods of Toledo;4850 NW Sylvania Ave;Toledo, OH 43623;MS;Doug Novak;(734) 388-8242
Bellhaven of Marion;199 Barks Rd W;Marion, OH 43302;R;Doug Amato;(517) 847-7948
Bellhaven of Kalamazoo;3222 Gull Rd;Kalamazoo, MI 49048;R;Chris Ferraro;(231) 460-1964
Bellhaven Court of Altoona;1125 Logan Blvd;Altoona, PA 16602;AL;Elaine Sorensen;(517) 573-9493
Bellhaven Rehabilitation & Nursing of Grove City;3985 Broadway;Grove City, OH 43123;R;Marie Vogel;(614) 555-7729
Bellhaven at Sycamore Ridge;7420 Sycamore Ridge Dr;Miamisburg, OH 45342;AL;Tom Bloom;(260) 365-6510
The Arbors at Bellhaven - Dayton;2210 Salem Ave;Dayton, OH 45406;MS;Ray Novak;(260) 254-7592
Bellhaven Healthcare Centre of Ashland;1631 Claremont Ave;Ashland, OH 44805;R;Carla Okafor;(517) 314-5115
Bellhaven of Port Clinton;1420 Harbor Point Dr;Port Clinton, OH 43452;R;Brenda Whitfield;(330) 733-6423
Bellhaven Shores of Erie;4930 W Lake Rd;Erie, PA 16505;AL|MS;Angela Quinn;(614) 792-9343
Bellhaven of Kettering;3313 Wilmington Pike;Kettering, OH 45429;R;Priya Ashby;(231) 269-5449
Bellhaven Gardens of Monroe;750 Stewart Rd;Monroe, MI 48162;AL;Phil Mabry;(814) 412-2218
Bellhaven of Tiffin;45 St Lawrence Dr;Tiffin, OH 44883;R;Walt Osei;(260) 589-2589
Bellhaven of Marietta;805 Colegate Dr;Marietta, OH 45750;R;Rosa Dietz;(614) 337-1967
Bellhaven Crossings of Lima;3115 N Cole St;Lima, OH 45801;AL;Tricia Fitch;(231) 539-3617
Bellhaven of Zanesville;2680 Maple Ave;Zanesville, OH 43701;R;Dale Amato;(814) 599-2533
Bellhaven of Chagrin Falls;150 River St;Chagrin Falls, OH 44022;AL;Dale Mabry;(231) 283-7448
Bellhaven Willow Creek;8060 Willow Creek Ln;Portage, MI 49024;MS;Walt Mabry;(419) 394-5494
Bellhaven of Ashtabula;3156 W Prospect Rd;Ashtabula, OH 44004;R;Ned Green;(260) 440-4975
Bellhaven of Owosso;1120 W Main St;Owosso, MI 48867;AL;Gloria Lambert;(734) 503-1363
Bellhaven of Portsmouth;2222 Gallia St;Portsmouth, OH 45662;R;Tanya Quinn;(330) 431-2495
Bellhaven of Batavia;2000 Hospital Dr;Batavia, OH 45103;R;Elaine Lindqvist;(231) 698-3092
Bellhaven at Union Square;118 Union Square Dr;New Albany, OH 43054;AL;Phil Holloway;(330) 519-9639
Bellhaven of Carlisle;640 Walnut Bottom Rd;Carlisle, PA 17015;R;Ken Ashby;(260) 386-7765
Amberly Manor;4390 Darrow Rd;Hudson, OH 44236;AL;Tom Trent;(330) 228-4392
Bellhaven of Chesterton;1250 NW Franklin Street;Chesterton, IN 46304;R;Karen Reyes;(216) 551-3978"""
CODES = {"R": R, "AL": AL, "MS": MS}

def accounts():
    base = {"chow_current_account": "", "duplicate_of_account": "", "note": "", "status": "Active", "created_by_candidate": False}
    out = [{**base, "account_id": i, "name": f"{n} (Parent Account)", "billing_street": "", "billing_city": "", "billing_state": "",
            "billing_zip": "", "care_type": "", "phone": "", "parent_id": "", "lifetime_revenue": 0, "outstanding_ar": 0} for i, n in PARENTS.items()]
    keys = ["account_id","name","billing_street","billing_city","billing_state","billing_zip","care_type","phone","parent_id","lifetime_revenue","outstanding_ar"]
    return out + [{**base, **dict(zip(keys, r))} for r in ROWS]
