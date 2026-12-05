# Setup (Hinglish)

## 1. Products daalo (`products.csv`)
Columns: `id,title,category,market,link,price,images`
- `category`: fashion / beauty / jewellery / bags / footwear / homedecor
- `market`: IN ya US  (IN accounts ko INR, US ko USD products)
- `link`: aapka affiliate link
- `images`: `|` se alag 1-5 photo URLs (affiliate feed / merchant ki official images). 3+ photos = acchi video.
Sample file dummy hai, apne real products se replace karo. Jitne zyada products, utna kam repeat.

## 2. Pinterest
1. 5 accounts ko Business account banao.
2. developers.pinterest.com -> app banao -> scopes: boards:read, boards:write, pins:read, pins:write
3. Har account ke liye access token generate karo.
4. NOTE: Trial access me pins public nahi hote. Public ke liye Standard access ka upgrade lena padta hai
   (demo video chahiye). Trial me API base `https://api-sandbox.pinterest.com/v5` hota hai.

## 3. GitHub
1. Naya **public** repo banao, ye poora folder upload karo.
2. Settings -> Secrets and variables -> Actions -> Secrets: PINTEREST_TOKEN_1 ... PINTEREST_TOKEN_5
   (Variables me PINTEREST_API_BASE sirf sandbox ke liye).
3. Actions tab -> workflow enable -> "Run workflow" se test karo.
4. Optional: `music/` folder me royalty-free .mp3 daalo, video me background music aa jayega.

## 4. Local test (bina token)
    pip install -r requirements.txt
    python run.py --dry-run --force --kind video     # out/ me video + SEO text
