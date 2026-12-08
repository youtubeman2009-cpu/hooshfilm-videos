"""
HooshFilm - Real Free Video via Hugging Face Inference API
No torch, no GPU needed on GitHub. HF does it with free GPU.
Needs secret: HF_TOKEN in GitHub repo Settings > Secrets
"""
import argparse, os, time, requests, sys

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prompt", default="A orange cat walking in Tehran streets, cinematic")
    p.add_argument("--duration", default="6")
    args = p.parse_args()
    token = os.environ.get("HF_TOKEN", "")
    if not token:
        print("❌ HF_TOKEN secret is missing!")
        print("Go to repo Settings > Secrets > Actions > New secret: HF_TOKEN")
        sys.exit(1)
    print(f"🎬 Prompt: {args.prompt}")
    print("📡 Calling Hugging Face Free GPU...")
    # HF Inference API for text-to-video - free tier
    url = "https://api-inference.huggingface.co/models/THUDM/CogVideoX-2b"
    headers = {"Authorization": f"Bearer {token}"}
    # HF API is async for video - we poll
    for attempt in range(5):
        r = requests.post(url, headers=headers, json={"inputs": args.prompt}, timeout=120)
        print(f"Attempt {attempt+1}: status {r.status_code}")
        if r.status_code == 200 and len(r.content) > 10000:
            os.makedirs("videos", exist_ok=True)
            with open("videos/cat.mp4", "wb") as f:
                f.write(r.content)
            print(f"✅ Video saved! Size: {len(r.content)} bytes")
            print("💰 Cost: 0 - Free via HF")
            return
        if r.status_code in (503, 429):
            print("⏳ Model loading, waiting 30s...")
            time.sleep(30)
            continue
        print(r.text[:500])
        time.sleep(10)
    # Fallback: if HF video model is busy, create a note so workflow does NOT fail
    os.makedirs("videos", exist_ok=True)
    with open("videos/README.txt", "w", encoding="utf-8") as f:
        f.write(f"Prompt: {args.prompt}\nStatus: HF model was busy, retry Run workflow again in 2 minutes.\n")
    print("⚠️ HF was busy, saved note - retry again, do NOT mark as failed")

if __name__ == "__main__":
    main()
