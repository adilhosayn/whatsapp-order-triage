"""Made up message patterns, one per line, used only to build training data.

Words in {braces} are filled in at random by make_data.py.
"""
PHRASES = {}

PHRASES["new_order"] = """
{qty} {colour} {item} chahiye
mujhe {qty} {item} order karna hai
{item} chahiye {colour} color mein
i want to order {qty} {item}
please send me {qty} {colour} {item}
{qty} {item} aur {qty} {item2} bhej dein
order note kar lein {qty} {item}
{qty} {item}\\n{name}\\n{address}\\n{phone}
{item} book kar dein mere liye
i need {qty} {item} by friday
{name} here. {qty} {item} please, {address}
{qty} {colour} {item} pack kar dein cod
mujhe wo {colour} wala {item} lena hai
{item} size {size} bhijwa dein {city}
meri taraf se {qty} {item} ka order
order: {qty} {item}, {qty2} {item2}
would like to buy the {colour} {item}
{item} {qty} adad chahiyen
ammi ke liye ek {item} lena hai
kya main {qty} {item} order kar sakti hun
mera order le lein, {qty} {item} size {size}
{colour} {item} reserve kar dein main abhi address bhejta hun
new order {qty} {item} {address}
{qty} {item} deliver kar dein {address}
bhai {item} mangwana hai {city} mein
i'd like {qty} of the {item} in {colour}
{item} final hai, {colour} wala bhej dein
ek {item} size {size} mere naam pe likh lein
shaadi ke liye {qty} {item} chahiye hain jaldi
{qty} pcs {item} kar dein
can you pack {qty} {item} for me
please book {item} {colour} size {size}
{item} aur {item2} dono lene hain
hum ne {qty} {item} lene hain {city} ke liye
{qty} {item} ghar pe mangwane hain
mere liye bhi ek {colour} {item} rakh lein
{item} order karna tha
{qty} {item} de dein, address {address}
get me {qty} {item} please
haan ji {item} chahiye address likh lein {address}
{colour} {item} pasand aya hai, order kar dein
sending a gift, {qty} {item} to {address}
{item} ka order dena hai kaise dun
okay confirm, {qty} {item}, {name}, {phone}
dukaan wale bhai {qty} {item} bhej do
{qty} {item} {colour} aur {qty2} {colour} total parcel {city}
i will buy {qty} {item}, cash on delivery
do you take orders here? need {qty} {item}
behan ke liye {colour} {item} aur mere liye {item2}
{item} jaldi chahiye order laga dein
"""

PHRASES["payment"] = """
payment kar di hai {method} se
order {order} ki payment ho gayi hai
rs {amount} bhej diye hain check karein
i have sent {amount} through {method}
paid {amount} for order {order}, tid {tid}
screenshot bhej diya hai payment ka
account number bhej dein
{method} number kya hai
how can i pay
payment kaise karni hai
cod available hai
kya cash on delivery ho sakta hai
{amount} transfer kar diye {method} se please confirm
tid {tid} order {order}
paise mil gaye kya
did you receive my payment
payment received? sent {amount} yesterday
advance kitna dena hoga
{method} pe bhej dun paise
bank account ki detail de dein
do you accept bank transfer
card se payment ho jati hai
money sent from my wife's {method} account
payment abhi karun ya delivery pe
maine paisay jama karwa diye hain
{amount} {method} kar diye, {name} ke naam se
transaction id {tid} please check
online transfer done
kis account mein paise bhejne hain
aap ka {method} account title kya hai
payment link hai koi
payment fail ho gayi dobara bhejun
do i need to pay in advance
paisay cut gaye hain lekin confirm nahi hua
slip attach kar di hai dekh lein
order {order} paid
{amount} bhej raha hun abhi
raat ko {method} karwa dunga
main ne full payment kar di thi {amount}
please check your {method}, i sent the amount
qr code bhej dein payment ke liye
{method} se {amount} send kiye hain ref {tid}
kitne paise bhejne hain total
invoice bana dein main pay kar deta hun
payment ka proof ye raha
extra paise bhej diye ghalti se
kya qiston mein payment ho sakti hai
advance {amount} de diya hai baqi cod
is it ok if i pay when it arrives
IBAN send karein
"""

PHRASES["delivery"] = """
mera order kab ayega
order {order} kahan hai
where is my parcel
when will order {order} arrive
{city} mein delivery hoti hai
delivery charges kitne hain
do you deliver to {city}
abhi tak parcel nahi mila
parcel dispatch ho gaya kya
tracking number bhej dein
order {order} ka status bata dein
kitne din lagte hain {city} ke liye
any update on order {order}
is delivery free
rider kab ayega
courier ka naam kya hai
shipping to {city} how much
order kab tak pohanchega
{order} deliver nahi hua abhi tak
it has been {n} days and no parcel
kal tak mil jayega kya
delivery time kya hota hai
kya same day delivery hai {city} mein
aaj parcel aana tha nahi aya
which courier do you use
mera saman kab bhejen ge
order bheja hai ya nahi
{order} out for delivery hai kya
rider ne call nahi ki
do you ship outside pakistan
free delivery kitne ke order pe hai
has my order been shipped
{city} delivery kitne ki hai
parcel kis din milega
mera parcel atka hua hai {city} mein
sunday ko delivery hoti hai
expected date for {order}
order diye {n} din ho gaye kab ayega
kahan tak pohancha mera order
can i pick it up from your shop myself
tcs se bhejte hain ya leopards se
parcel aaj milega ya kal
please tell me when the {item} will reach {city}
i am waiting for my {item} since {n} days
tracking open nahi ho raha
delivery boy ka contact dein
{item} kab deliver hoga
cantt area mein bhi delivery karte hain
how long does it take to reach {city}
dispatch kab hoga {order}
"""

PHRASES["change_cancel"] = """
order {order} cancel kar dein
please cancel my order
order {order} ka size change karna hai
address change karna hai order {order} ka
{colour} ki jagah {colour2} kar dein
i want to change my order
ab nahi chahiye cancel kar dein
can you change the size to {size}
order {order} mein {item} bhi add kar dein
instead of {item} send {item2}
mera phone number change kar dein {phone}
ghalat address likh diya tha, naya address {address}
{item} nikal dein order {order} se
size {size} kar dein pehle wala nahi
i entered the wrong address
order cancel karna tha
delivery date aage kar dein
i no longer want the {item}
{qty} ki jagah {qty2} {item} kar dein
order {order} rok dein abhi mat bhejein
can i swap the {colour} one for {colour2}
please update address {address}
order wapis le lein mujhe nahi chahiye
mujhe exchange karna hai {item} size {size} se
add one more {item} to my order
{order} ko cancel samjhein
naam ghalat likha gaya hai order pe {name} kar dein
don't send it yet, i need to change something
color badal sakte hain kya order {order} ka
mera irada badal gaya hai order na bhejein
order {order} deliver kisi aur address pe karein {address}
please remove {item2} from order {order}
cod ki jagah {method} kar dein order {order}
{item} ka size bara kar dein order mein
dono order ek sath bhej dein {order} aur doosra
kya abhi bhi order edit ho sakta hai
i ordered by mistake please cancel
ghar shift ho gaye hain naya address {address}
order {order} mein {colour} likha hai {colour2} chahiye
cancel {order}
sirf {item} rakhein {item2} cancel
order postpone kar dein agle hafte
make it {qty2} instead of {qty}
do bar order ho gaya hai ek cancel kar dein
i need to correct my phone number
{item} choti lag rahi hai size {size} mein badal dein
delivery subah ke bajaye sham ko karwa dein order {order}
order {order} ruk sakta hai kya mujhe kuch add karna hai
changed my plan, cancel the {item}
exchange possible hai {size} se {size2}
"""

PHRASES["complaint"] = """
{item} phata hua aya hai
wrong color bhej diya
ghalat size bheja hai aap ne
refund chahiye
the {item} is damaged
bohat kharab quality hai
order {order} mein {item} missing hai
very disappointed with the {item}
paise wapis karein
koi reply nahi karta yahan
yeh fraud hai
{item} pe daagh laga hua hai
colour fade ho gaya {n} din mein
i want to return this
i received the wrong item
{item} toota hua nikla
worst service ever
silai khul gayi hai
{colour} manga tha {colour2} bhej diya
picture se bilkul different hai
{n} dafa message kiya koi jawab nahi
parcel khula hua tha
order {order} adha aya hai
stitching is very bad
nobody is answering my messages
yeh original nahi lag raha
rider ne badtameezi ki
mujhe apne paise wapis chahiye order {order}
{item} dho kar kharab ho gaya
it is torn from the side
size bilkul ghalat hai fit nahi araha
aap logon ne dhoka diya
i am not happy with this order
{qty} mangwaye thay {qty2} aye hain
box was empty when i opened it
shikayat hai aap se
kapra bohat ghatiya hai
paise zyada le liye rider ne
used {item} bheja hai aap ne
smell a rahi hai {item} se
never ordering again
this is not what i ordered
material cheap hai price ke hisab se
{item} ka rang alag hai jo dikhaya tha wo nahi
broken in the box, please do something
please fix this or give my money back
{item} {n} din mein hi kharab
ek paon ka size alag hai doosre ka alag
jo cheez mangwai thi wo ayi hi nahi, kuch aur nikla
button toote hue hain
"""

PHRASES["product_question"] = """
{item} kitne ka hai
price of {item}
{item} available hai
kon se colors hain {item} mein
what sizes do you have
{item} ki pics bhej dein
{colour} mein hai kya
is the {item} in stock
{item} ka kapra kaisa hai
stitched hai ya unstitched
discount mil sakta hai
sale kab lagegi
size {size} mil jayega
size chart bhej dein
is it pure cotton
{item} ka rate bata dein
aur designs dikhayen
do you have {item} in {colour}
new stock kab ayega
catalogue bhej dein
kya {item} {city} ki dukaan pe milega
last price kya hogi
{item} aur {item2} ka set hai kya
how much for {qty} {item}
video bana kar bhej dein {item} ki
{item} dhone se rang to nahi jata
can you show me more pictures
{item} bachon ke size mein hai
yeh wala piece hai abhi
{colour} wala khatam ho gaya kya
is this handmade
{item} ki quality kaisi hai
prices please
winter collection hai aap ke paas
kitne ka parega {item}
{item} men ke liye bhi hai
guarantee hai is ki
what is the length of the {item}
size {size} ka naap kya hai
{item} summer mein pehan sakte hain
kaunsa brand hai
real picture dikha dein
is the {item} good for a wedding
{item} heavy hai ya light
is {colour} dark or light
restock hoga {item}
kya {item} machine wash hota hai
gift packing karte hain
{item} ke sath {item2} match karega
shop ki timing kya hai
"""

PHRASES["needs_human"] = """
ok
hello
salam
g
acha
hmm
theek hai
kya hua
kal baat karte hain
aap ne kaha tha
wo wala kaam
bhai sun
kahan ho
?
call karein
i will tell you later
yaar pehle wali baat
who is this
wrong number
ji bhai
thank you
shukriya
haan
nahi
good morning
jumma mubarak
main {name} bol raha hun
kal aunga
abhi busy hun
we offer seo services
loan chahiye to contact karein
job vacancy hai
apna number dein
bhai mere dost ka masla hai
us din jo baat hui
😂😂
done
samajh nahi ayi
aap ka number {name} ne diya
join this group for offers
main wahi hun jo kal aya tha
let me ask my husband
soch kar batati hun
are you there
kuch poochna tha
can we talk about something else
electricity bill jama karwa diya
ghar pe sab theek
school ki chutti hai kal
meeting kab hai
"""

PHRASES = {k: [line.replace("\\n", "\n") for line in v.strip().splitlines()] for k, v in PHRASES.items()}

OPENERS = ["", "", "", "", "salam ", "assalam o alaikum ", "aoa ", "hi ", "hello ", "bhai ", "baji ", "sir ", "ji ", "sunein "]
CLOSERS = ["", "", "", "", "", " please", " plz", " jaldi", " shukriya", " thanks", " bata dein", "??", "!!", " ji"]
SLOTS = {
    "item": ["kurti", "kurtis", "khussa", "khussay", "shawl", "garam chadar", "dupatta", "dupatty", "jhumka", "jhumkay",
             "lawn suit", "3 piece suit", "suit", "jora", "cotton kurti", "earrings"],
    "colour": ["black", "white", "red", "blue", "green", "pink", "maroon", "kala", "safed", "laal", "neela", "golden", "grey", "cream"],
    "size": ["small", "medium", "large", "xl", "37", "38", "39", "40"],
    "city": ["lahore", "karachi", "islamabad", "multan", "quetta", "peshawar", "sialkot", "faisalabad", "gujrat", "sukkur"],
    "method": ["jazzcash", "easypaisa", "bank", "raast"],
    "name": ["ayesha", "bilal", "sana", "usman", "hina", "zara", "ahmed", "maryam", "kamran", "saba"],
    "address": ["house 5 street 2 model town lahore", "flat 9 clifton karachi", "gali 3 mohalla shah multan",
                "house 40 sector g 11 islamabad", "near main bazar sialkot", "block c johar town"],
}
SPELLINGS = {
    "chahiye": ["chahye", "chaiye", "chahie", "chiye"], "nahi": ["nai", "nhi", "nahin"], "hai": ["he", "h", "hy"],
    "hain": ["hen", "hn"], "karein": ["kren", "karen"], "kar": ["kr"], "dein": ["den", "dain", "do"], "mein": ["me", "main", "mn"],
    "bhej": ["bhj", "bej"], "kitne": ["kitny", "kitnay"], "please": ["plz", "pls"], "paise": ["paisay", "pesay"],
    "kya": ["kia"], "aap": ["ap"], "bohat": ["bht", "bahut"], "wapis": ["wapas"], "gaya": ["gya"], "raha": ["rha"],
    "order": ["ordr", "oder"], "payment": ["paymnt"], "delivery": ["dilivery"], "size": ["saiz"], "parcel": ["parsal"],
    "aya": ["aaya"], "abhi": ["abi"], "you": ["u"], "ghalat": ["galat"], "you're": ["ur"], "color": ["colour", "clr"],
}
