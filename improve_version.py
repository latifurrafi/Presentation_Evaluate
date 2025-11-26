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
original_video = 'presentation3.mov'
video_to_upload = compress_if_needed(original_video, size_limit_mb=500)

# Step 2: Upload and wait
print("\n[STEP 2] Video Upload & Processing")
video_file = upload_and_wait(video_to_upload)

# Step 3: Generate evaluation with RETRY & FALLBACK
print("\n[STEP 3] AI Analysis & Evaluation")
print("="*70)

prompt = """You are an expert presentation coach and communication specialist with 20+ years of experience evaluating professional speakers, academics, and business presenters. Analyze this presentation video in detail.

EVALUATION FRAMEWORK:

## 1. VERBAL COMMUNICATION (Weight: 30%)
Analyze and rate these sub-components:
- **Clarity & Articulation**: Pronunciation, enunciation, accent comprehensibility
- **Pacing & Rhythm**: Speed variation, strategic pauses, breath control
- **Vocal Quality**: Tone, pitch variation, volume modulation, energy level
- **Language Precision**: Word choice, grammar, technical accuracy, vocabulary richness
- **Filler Words**: Count and impact of "um", "uh", "like", "you know", etc.
- **Speech Fluency**: Smoothness of delivery, hesitations, sentence completion

Score: __/10 | Provide specific timestamps for strengths and weaknesses.

## 2. NON-VERBAL COMMUNICATION (Weight: 25%)
Evaluate these elements:
- **Posture & Stance**: Body positioning, weight distribution, stability, confidence projection
- **Hand Gestures**: Purposefulness, naturalness, alignment with message, frequency, variety
- **Facial Expressions**: Authenticity, emotional congruence, engagement level, smile quality
- **Body Movement**: Purposeful movement vs. nervous fidgeting, spatial awareness
- **Physical Energy**: Enthusiasm, vitality, presence, charisma
- **Professional Appearance**: Attire appropriateness, grooming, on-camera presence

Score: __/10 | Note specific moments of strong/weak non-verbal communication.

## 3. EYE CONTACT & AUDIENCE CONNECTION (Weight: 15%)
Assess:
- **Camera Engagement**: Consistency and duration of direct camera eye contact
- **Gaze Pattern**: Natural vs. reading from notes/slides/screen
- **Connection Quality**: Ability to create personal rapport through the camera
- **Confidence Projection**: Eye contact as indicator of self-assurance

Score: __/10 | Percentage estimate of direct eye contact time.

## 4. CONTENT STRUCTURE & ORGANIZATION (Weight: 20%)
Evaluate:
- **Opening Impact**: Hook effectiveness, introduction clarity, agenda setting
- **Logical Flow**: Coherent progression, clear transitions, argument structure
- **Depth & Accuracy**: Subject matter mastery, evidence quality, examples relevance
- **Message Clarity**: Key takeaways, main points memorability
- **Time Management**: Pacing appropriate to content density
- **Closing Strength**: Summary effectiveness, call-to-action, memorable ending

Score: __/10 | Identify strongest and weakest content sections.

## 5. VISUAL AIDS & PRODUCTION QUALITY (Weight: 10%)
Analyze if applicable:
- **Visual Design**: Slide quality, graphics, text readability, professional polish
- **Visual Integration**: Timing of visuals with narration, relevance, distraction level
- **Technical Quality**: Video resolution, audio clarity, lighting, framing, background
- **On-Screen Elements**: Text overlays, animations, supplementary graphics

Score: __/10 | NA if no visual aids used.

---

## ANALYSIS METHODOLOGY:
1. **Initial Observation** (0:00 to end): Watch completely and note first impressions
2. **Detailed Breakdown**: Identify 5-7 specific moments (with timestamps) that exemplify strengths or areas for improvement
3. **Pattern Recognition**: Note recurring behaviors (both positive and negative)
4. **Comparative Assessment**: Compare against professional presentation standards

## OUTPUT REQUIREMENTS:

### A. QUANTITATIVE SCORES
- Category Scores: Provide individual scores (X/10) for all 5 categories
- Weighted Overall Score: Calculate based on category weights = __/10
- Percentile Ranking: Estimate where this presentation falls (e.g., "Top 25% of presenters")

### B. QUALITATIVE ANALYSIS
For each category:
1. **Key Strengths** (2-3 specific observations with timestamps)
2. **Critical Weaknesses** (1-2 specific issues with timestamps)
3. **Pattern Analysis** (recurring behaviors)

### C. TIMESTAMP REFERENCES
Provide at least 6-8 specific timestamps highlighting:
- Best moment in the presentation
- Weakest moment requiring improvement
- Examples of effective techniques
- Instances of distracting behaviors

### D. MEASURABLE METRICS
When possible, provide:
- Filler words per minute
- Speaking rate (words per minute - estimate 100-150 as ideal)
- Eye contact percentage (e.g., "maintains direct camera contact ~75% of time")
- Gesture frequency
- Smile/engagement moments

### E. IMPROVEMENT ROADMAP
Prioritize 5 actionable recommendations:
1. **CRITICAL** (Must fix immediately - highest impact)
2. **HIGH PRIORITY** (Significant improvement potential)
3. **MEDIUM PRIORITY** (Polish and refinement)
4. **ADVANCED** (For mastery level)
5. **BONUS** (Optional enhancement)

For each recommendation:
- Specific action to take
- Why it matters
- How to practice it
- Expected improvement timeline

### F. OVERALL ASSESSMENT
- One-sentence summary of presentation effectiveness
- Primary strength to leverage
- Primary weakness to address
- Target audience suitability
- Context recommendation (where this presentation style would excel)

---

Be specific, constructive, and reference concrete examples from the video. Use professional coaching language that balances encouragement with honest critique. Your evaluation should help the presenter level up their skills systematically."""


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
