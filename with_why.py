# import google.generativeai as genai
# import time
# import os
# import subprocess

# def compress_if_needed(input_file, output_file="compressed.mp4", size_limit_mb=500):
#     size_mb = os.path.getsize(input_file) / (1024 * 1024)

#     if size_mb <= size_limit_mb:
#         print(f"✓ File is {size_mb:.2f} MB → compression NOT needed.")
#         return input_file

#     print(f"⚠ File is {size_mb:.2f} MB → compressing...")

#     # ---- PASS 1 ----
#     pass1 = [
#         "ffmpeg", "-y",
#         "-i", input_file,
#         "-c:v", "libx264",
#         "-b:v", "3500k",
#         "-pass", "1",
#         "-an",
#         "-f", "mp4",
#         os.devnull
#     ]
    
#     subprocess.run(pass1, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

#     # ---- PASS 2 ----
#     pass2 = [
#         "ffmpeg", "-y",
#         "-i", input_file,
#         "-c:v", "libx264",
#         "-b:v", "3500k",
#         "-pass", "2",
#         "-c:a", "aac",
#         "-b:a", "160k",
#         output_file
#     ]

#     subprocess.run(pass2, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

#     compressed_size = os.path.getsize(output_file) / (1024 * 1024)
#     print(f"✓ Compressed from {size_mb:.2f} MB → {compressed_size:.2f} MB")

#     # Clean up log files
#     for log_file in ['ffmpeg2pass-0.log', 'ffmpeg2pass-0.log.mbtree']:
#         if os.path.exists(log_file):
#             os.remove(log_file)

#     return output_file


# def upload_and_wait(video_path):
#     """Upload video and wait for processing to complete"""
#     print(f"\n[UPLOAD] Starting upload: {video_path}")
#     video_file = genai.upload_file(path=video_path)
#     print(f"✓ Uploaded file: {video_file.display_name} (URI: {video_file.name})")
    
#     print("[PROCESSING] Waiting for video to be ready...", end='')
#     while video_file.state.name == "PROCESSING":
#         print('.', end='', flush=True)
#         time.sleep(10)
#         video_file = genai.get_file(video_file.name)
    
#     if video_file.state.name == "FAILED":
#         raise ValueError(f"Video processing failed")
    
#     print(f"\n✓ Video processing complete: {video_file.state.name}")
    
#     # Safely access video metadata (protobuf object)
#     if hasattr(video_file, 'video_metadata') and video_file.video_metadata:
#         try:
#             if hasattr(video_file.video_metadata, 'video_duration'):
#                 duration = video_file.video_metadata.video_duration
#                 print(f"  - Duration: {duration}")
#         except Exception:
#             pass
    
#     return video_file


# # Main execution with VERBOSE mode
# print("="*70)
# print("PRESENTATION EVALUATION SYSTEM - VERBOSE MODE")
# print("="*70)

# genai.configure(api_key='AIzaSyDMOVB1XOBRwL2E86nMy8pKA8OBYsVFhOE')

# # Use Gemini 2.5 Flash
# print("\n[MODEL] Using: gemini-2.5-flash")
# model = genai.GenerativeModel('gemini-2.5-flash')

# # Step 1: Compress if needed
# print("\n[STEP 1] Video Compression Check")
# original_video = 'presentation.mp4'
# video_to_upload = compress_if_needed(original_video, size_limit_mb=500)

# # Step 2: Upload and wait
# print("\n[STEP 2] Video Upload & Processing")
# video_file = upload_and_wait(video_to_upload)

# # Step 3: Generate evaluation with STREAMING
# print("\n[STEP 3] AI Analysis & Evaluation")
# print("="*70)

# prompt = """Analyze this presentation video comprehensively and evaluate:

# 1. **Speech Quality** (clarity, pacing, tone, pronunciation, filler words, volume)
# 2. **Body Language and Gestures** (posture, hand movements, confidence, naturalness)
# 3. **Eye Contact and Engagement** (camera connection, presence, audience awareness)
# 4. **Content Delivery** (organization, clarity, effectiveness, message impact)

# EVALUATION FORMAT:
# For each category:
# - Provide detailed observations with specific examples from the video
# - Give a score out of 10 with clear justification
# - Note strengths and weaknesses

# Finally:
# - Calculate an **OVERALL RATING out of 10** (weighted average)
# - Provide 3-5 specific, actionable improvement suggestions

# Be thorough and analytical in your assessment."""

# print("\n[ANALYSIS] Starting evaluation (streaming response)...\n")
# print("-"*70)
# print()

# try:
#     # Use streaming mode with timeout
#     response = model.generate_content(
#         [video_file, prompt],
#         stream=True,
#         request_options={"timeout": 600}  # 10 minute timeout
#     )
    
#     # Stream the response chunks as they arrive
#     full_text = ""
#     chunk_count = 0
    
#     for chunk in response:
#         if chunk.text:
#             print(chunk.text, end='', flush=True)
#             full_text += chunk.text
#             chunk_count += 1
    
#     print("\n")
#     print("-"*70)
#     print(f"✓ Analysis complete!")
#     print(f"  - Response length: {len(full_text)} characters")
#     print(f"  - Chunks received: {chunk_count}")
    
# except Exception as e:
#     print(f"\n[ERROR] {type(e).__name__}: {e}")
#     print("\nTroubleshooting tips:")
#     print("  1. Check your internet connection")
#     print("  2. Verify API key is valid and has quota")
#     print("  3. Try with a shorter video (< 5 minutes)")
#     print("  4. Check if gemini-2.5-flash is available in your region")
#     print("  5. Try gemini-2.0-flash as fallback")

# # Step 4: Clean up
# if video_to_upload != original_video:
#     os.remove(video_to_upload)
#     print(f"\n[CLEANUP] ✓ Removed temporary compressed file")

# print("\n" + "="*70)
# print("EVALUATION COMPLETE")
# print("="*70)






import google.generativeai as genai
from google.api_core import retry
import time
import os
import subprocess

def compress_if_needed(input_file, output_file="compressed.mp4", size_limit_mb=500):
    size_mb = os.path.getsize(input_file) / (1024 * 1024)

    if size_mb <= size_limit_mb:
        print(f"✓ File is {size_mb:.2f} MB → compression NOT needed.")
        return input_file

    print(f"⚠ File is {size_mb:.2f} MB → compressing...")

    # ---- PASS 1 ----
    pass1 = [
        "ffmpeg", "-y",
        "-i", input_file,
        "-c:v", "libx264",
        "-b:v", "3500k",
        "-pass", "1",
        "-an",
        "-f", "mp4",
        os.devnull
    ]
    
    subprocess.run(pass1, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # ---- PASS 2 ----
    pass2 = [
        "ffmpeg", "-y",
        "-i", input_file,
        "-c:v", "libx264",
        "-b:v", "3500k",
        "-pass", "2",
        "-c:a", "aac",
        "-b:a", "160k",
        output_file
    ]

    subprocess.run(pass2, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    compressed_size = os.path.getsize(output_file) / (1024 * 1024)
    print(f"✓ Compressed from {size_mb:.2f} MB → {compressed_size:.2f} MB")

    # Clean up log files
    for log_file in ['ffmpeg2pass-0.log', 'ffmpeg2pass-0.log.mbtree']:
        if os.path.exists(log_file):
            os.remove(log_file)

    return output_file


def upload_and_wait(video_path):
    """Upload video and wait for processing to complete"""
    print(f"\n[UPLOAD] Starting upload: {video_path}")
    video_file = genai.upload_file(path=video_path)
    print(f"✓ Uploaded file: {video_file.display_name} (URI: {video_file.name})")
    
    print("[PROCESSING] Waiting for video to be ready...", end='')
    while video_file.state.name == "PROCESSING":
        print('.', end='', flush=True)
        time.sleep(10)
        video_file = genai.get_file(video_file.name)
    
    if video_file.state.name == "FAILED":
        raise ValueError(f"Video processing failed")
    
    print(f"\n✓ Video processing complete: {video_file.state.name}")
    
    # Safely access video metadata
    if hasattr(video_file, 'video_metadata') and video_file.video_metadata:
        try:
            if hasattr(video_file.video_metadata, 'video_duration'):
                duration = video_file.video_metadata.video_duration
                print(f"  - Duration: {duration}")
        except Exception:
            pass
    
    return video_file


def is_retryable_error(e):
    """Check if error should trigger retry"""
    # Check for 503 (overloaded) or 429 (rate limit)
    if hasattr(e, 'code'):
        if e.code in [503, 429, 500]:
            return True
    
    # Check error message
    error_str = str(e).lower()
    if any(keyword in error_str for keyword in ['overloaded', 'unavailable', 'timeout', '503', '429']):
        return True
    
    return False


def generate_with_retry_and_fallback(video_file, prompt, models_to_try):
    """Try generation with multiple models and automatic retry"""
    
    for model_name in models_to_try:
        print(f"\n[MODEL] Attempting with: {model_name}")
        model = genai.GenerativeModel(model_name)
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    wait_time = (2 ** attempt) * 5  # Exponential backoff: 5s, 10s, 20s
                    print(f"  ⟳ Retry attempt {attempt + 1}/{max_retries} after {wait_time}s...")
                    time.sleep(wait_time)
                
                # Use streaming mode
                response = model.generate_content(
                    [video_file, prompt],
                    stream=True,
                    request_options={"timeout": 600}
                )
                
                # If we get here, streaming started successfully
                full_text = ""
                chunk_count = 0
                
                for chunk in response:
                    if chunk.text:
                        print(chunk.text, end='', flush=True)
                        full_text += chunk.text
                        chunk_count += 1
                
                # Success!
                print("\n")
                print("-"*70)
                print(f"✓ Analysis complete with {model_name}!")
                print(f"  - Response length: {len(full_text)} characters")
                print(f"  - Chunks received: {chunk_count}")
                return full_text
                
            except Exception as e:
                error_msg = str(e)
                
                if is_retryable_error(e):
                    if attempt < max_retries - 1:
                        print(f"\n  ⚠ Retryable error: {type(e).__name__}")
                        continue
                    else:
                        print(f"\n  ✗ Max retries reached for {model_name}")
                        break  # Try next model
                else:
                    # Non-retryable error
                    print(f"\n  ✗ Non-retryable error with {model_name}: {error_msg}")
                    break  # Try next model
    
    # All models failed
    raise Exception("All models and retries exhausted. Please try again later.")


# Main execution
print("="*70)
print("PRESENTATION EVALUATION SYSTEM - VERBOSE MODE")
print("="*70)

genai.configure(api_key='AIzaSyDMOVB1XOBRwL2E86nMy8pKA8OBYsVFhOE')

# Step 1: Compress if needed
print("\n[STEP 1] Video Compression Check")
original_video = 'presentation.mp4'
video_to_upload = compress_if_needed(original_video, size_limit_mb=500)

# Step 2: Upload and wait
print("\n[STEP 2] Video Upload & Processing")
video_file = upload_and_wait(video_to_upload)

# Step 3: Generate evaluation with RETRY & FALLBACK
print("\n[STEP 3] AI Analysis & Evaluation")
print("="*70)

prompt = """You are an expert-level Presentation Coach, Behavioral Analyst, and Multimodal Communication Specialist with 20+ years of experience. Analyze the full presentation video with maximum precision using deep multimodal reasoning.

Your job is to evaluate the speaker with objective, frame-level, gesture-level, and behavior-level accuracy. Do NOT give generic feedback—every insight must be supported by timestamps and visual evidence detected in the video.

==================================================================
SECTION 1 — ADVANCED MULTIMODAL ANALYSIS REQUIREMENTS
==================================================================

You MUST perform the following:

### ✔ FRAME-BY-FRAME GESTURE & MOVEMENT TRACKING
- Identify major frames where gestures occur (e.g., 00:12, 00:14, 00:15…)
- Describe EXACTLY what gesture or movement happened in each moment
- Explain why each gesture is GOOD, BAD, or NEUTRAL
- Evaluate motion smoothness, intensity, direction, and timing
- Detect micro-gestures (finger movement, face tightening, eyebrow lift, etc.)
- Mark any distracting movements (fidgeting, shifting, unnecessary hand motion)

### ✔ GESTURE–SPEECH ALIGNMENT CHECK
For each detected gesture:
- Identify the spoken words during the gesture (approximate verbatim)
- State whether the gesture MATCHES or MISALIGNS with the meaning
- Explain WHY it matches or mismatches
- Score the alignment on a scale of 1–10

### ✔ EYE CONTACT PRECISION TRACKING
For every 5–10 seconds:
- Determine if the speaker is looking at the camera, away, down, or reading
- Mark timestamps where eye contact breaks
- Estimate eye contact percentage with formula:
  (time looking directly at camera / total speaking time) × 100

### ✔ VERBAL–NONVERBAL COHERENCE
Evaluate if:
- Voice tone matches facial expression
- Hand movement matches speech intention
- Emotion matches content
- Energy level matches message importance

Highlight mismatches with timestamps.

---

==================================================================
SECTION 2 — CATEGORY-BASED PROFESSIONAL EVALUATION
==================================================================

## 1. VERBAL COMMUNICATION (Weight: 30%)
Evaluate and score:
- Clarity & articulation
- Pacing & rhythm
- Vocal variety
- Language precision
- Filler word frequency (count them)
- Speech fluency

Provide:
- Score out of 10
- 3 strengths + timestamps
- 2 weaknesses + timestamps
- Estimated words per minute (WPM)
- Filler words per minute

---

## 2. NON-VERBAL COMMUNICATION (Weight: 25%)
Evaluate:
- Posture, stance, body stability
- Hand gesture purposefulness
- Facial expression authenticity
- Body movement control
- Professional appearance

Provide:
- Score out of 10
- Timestamped strengths/weaknesses
- Gesture frequency (per minute)
- Gesture quality score (1–10)
- Body-movement quality score (1–10)

---

## 3. EYE CONTACT & AUDIENCE CONNECTION (Weight: 15%)
Evaluate:
- Camera engagement
- Gaze stability
- Confidence projection

Provide:
- Score out of 10
- % of eye contact (with timestamps)
- Moments of strong/weak engagement

---

## 4. CONTENT STRUCTURE & ORGANIZATION (Weight: 20%)
Evaluate:
- Opening impact
- Logical flow
- Transitions
- Message clarity
- Closing strength

Provide:
- Score out of 10
- Best section + weakest section
- Key timestamps

---

## 5. VISUAL AIDS & PRODUCTION QUALITY (Weight: 10%)
If visuals are present:
- Quality
- Timing
- Relevance

Provide:
- Score out of 10
- Technical observations
- Lighting and framing accuracy

---

==================================================================
SECTION 3 — FRAME-BY-FRAME GESTURE REPORT
==================================================================

Provide a table:

| Timestamp | Gesture | Description | Good/Bad | Reason | Speech Alignment | Alignment Score |
|-----------|----------|-------------|----------|--------|------------------|-----------------|

At least **12–20 gesture entries**.

---

==================================================================
SECTION 4 — MOTION ANALYTICS REPORT
==================================================================

Provide:

### ✔ Movement Heatmap (text description)
- Areas where the body was stable
- Areas where excessive swaying occurred

### ✔ Misaligned Motion Events
List moments where:
- Body movement contradicted speech meaning
- Hand gestures were too early or too late
- Gesture intensity mismatched message tone

Provide timestamps and explanations.

---

==================================================================
SECTION 5 — OVERALL SCORING
==================================================================

Provide:

- Individual category scores (x/10)
- Weighted final score (x/10)
- Percentile ranking among professional presenters
- One-sentence summary

---

==================================================================
SECTION 6 — IMPROVEMENT ROADMAP (Highly Actionable)
==================================================================

Provide exactly **5 priority tasks**:

1. CRITICAL FIX (highest impact)  
2. HIGH PRIORITY IMPROVEMENT  
3. MEDIUM PRIORITY REFINEMENT  
4. ADVANCED SKILL DEVELOPMENT  
5. BONUS ENHANCEMENT  

For each:
- Exact recommended change
- Why it matters
- How to practice it
- Expected improvement timeline (days/weeks)

---

==================================================================
SECTION 7 — FINAL COACHING SUMMARY
==================================================================

Provide:
- Core strengths
- Core weaknesses
- Behavioral patterns
- Communication style label (e.g., “Confident Informer”, “Energetic Narrator”)
- Context where this speaking style excels
- Final recommended practice strategy"""


print("\n[ANALYSIS] Starting evaluation with retry logic...\n")
print("-"*70)
print()

try:
    models_to_try = [
        'gemini-2.5-flash'
    ]
    
    result = generate_with_retry_and_fallback(video_file, prompt, models_to_try)
    
except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}: {e}")
    print("\nAll retry attempts failed. Suggestions:")
    print("  1. Wait 5-10 minutes and try again (server may be overloaded)")
    print("  2. Try during off-peak hours")
    print("  3. Check API quota at: https://aistudio.google.com/")
    print("  4. Verify your API key has proper permissions")
    print("  5. Try with a shorter video (< 2 minutes)")

# Step 4: Clean up
if video_to_upload != original_video:
    os.remove(video_to_upload)
    print(f"\n[CLEANUP] ✓ Removed temporary compressed file")

print("\n" + "="*70)
print("EVALUATION COMPLETE")
print("="*70)
