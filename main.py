# import google.generativeai as genai

# genai.configure(api_key='AIzaSyDMOVB1XOBRwL2E86nMy8pKA8OBYsVFhOE')
# model = genai.GenerativeModel('gemini-2.5-flash')

# video_file = genai.upload_file(path='presentation.mp4')

# prompt = """Analyze this presentation video and evaluate:
# 1. Speech quality (clarity, pacing, tone)
# 2. Body language and gestures
# 3. Eye contact and posture
# 4. Overall presentation effectiveness
# Provide scores and detailed feedback."""

# response = model.generate_content([video_file, prompt])
# print(response.text)



# import google.generativeai as genai
# import time

# genai.configure(api_key='AIzaSyDMOVB1XOBRwL2E86nMy8pKA8OBYsVFhOE')
# model = genai.GenerativeModel('gemini-2.5-flash')

# # Upload the video file
# video_file = genai.upload_file(path='presentation.mov')
# print(f"Uploaded file: {video_file.display_name}")

# # Wait for the file to be processed
# print("Waiting for video processing...")
# while video_file.state.name == "PROCESSING":
#     print('.', end='', flush=True)
#     time.sleep(10)
#     video_file = genai.get_file(video_file.name)

# # Check if processing failed
# if video_file.state.name == "FAILED":
#     raise ValueError(f"Video processing failed: {video_file.state.name}")

# print(f"\nVideo processing complete: {video_file.uri}")

# # Now generate content
# prompt = """Analyze this presentation video and evaluate:
# 1. Speech quality (clarity, pacing, tone)
# 2. Body language and gestures
# 3. Eye contact and posture
# 4. Overall presentation effectiveness
# Provide scores and detailed feedback."""

# response = model.generate_content([video_file, prompt])
# print(response.text)


# import google.generativeai as genai
# import time
# import subprocess
# import os

# def compress_video(input_file, output_file='compressed_video.mp4'):
#     """Compress video to reduce file size"""
#     command = [
#         'ffmpeg', '-i', input_file,
#         '-vcodec', 'h264',           # Efficient codec
#         '-crf', '28',                # Quality (18-28, higher=smaller)
#         '-preset', 'fast',           # Encoding speed
#         '-vf', 'scale=1280:-1',      # Reduce to 720p width
#         '-b:v', '800k',              # Video bitrate
#         '-b:a', '96k',               # Audio bitrate
#         output_file,
#         '-y'                         # Overwrite output
#     ]
    
#     print(f"Compressing video...")
#     subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
#     original_size = os.path.getsize(input_file) / (1024*1024)
#     compressed_size = os.path.getsize(output_file) / (1024*1024)
#     print(f"Original: {original_size:.2f} MB → Compressed: {compressed_size:.2f} MB")
    
#     return output_file

# genai.configure(api_key='AIzaSyDMOVB1XOBRwL2E86nMy8pKA8OBYsVFhOE')
# model = genai.GenerativeModel('gemini-2.5-flash')

# # Compress the video first
# compressed_video = compress_video('presentation.mp4')

# # Upload compressed video with lower FPS
# video_file = genai.upload_file(path=compressed_video)
# print(f"Uploaded file: {video_file.display_name}")

# # Wait for processing
# print("Waiting for video processing...")
# while video_file.state.name == "PROCESSING":
#     print('.', end='', flush=True)
#     time.sleep(10)
#     video_file = genai.get_file(video_file.name)

# if video_file.state.name == "FAILED":
#     raise ValueError(f"Video processing failed")

# print(f"\nVideo processing complete: {video_file.uri}")

# # Modified prompt with rating
# # prompt = """Analyze this presentation video and evaluate:

# # 1. Speech Quality (clarity, pacing, tone, pronunciation)
# # 2. Body Language and Gestures (natural movements, hand gestures, posture)
# # 3. Eye Contact and Engagement (camera connection, confidence)
# # 4. Content Delivery (organization, effectiveness)

# # For each category, provide:
# # - Score and Detailed feedback"""

# prompt = """Analyze this presentation video and evaluate:
# 1. Speech quality (clarity, pacing, tone)
# 2. Body language and gestures
# 3. Eye contact and posture
# 4. Overall presentation effectiveness
# Provide scores and detailed feedback."""


# response = model.generate_content([video_file, prompt])
# print(response.text)

# # Clean up compressed file
# os.remove(compressed_video)





import google.generativeai as genai
import time
import os
import subprocess

def compress_if_needed(input_file, output_file="compressed.mp4", size_limit_mb=500):
    size_mb = os.path.getsize(input_file) / (1024 * 1024)

    # If file is under limit → no need to compress  
    if size_mb <= size_limit_mb:
        print(f"File is {size_mb:.2f} MB → compression NOT needed.")
        return input_file

    print(f"File is {size_mb:.2f} MB → compressing...")

    # ---- PASS 1 ----
    pass1 = [
        "ffmpeg", "-y",
        "-i", input_file,
        "-c:v", "libx264",
        "-b:v", "3500k",     # good for 1080p/720p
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
    print(f"Compressed from {size_mb:.2f} MB → {compressed_size:.2f} MB")

    # Clean up log files created by two-pass encoding
    for log_file in ['ffmpeg2pass-0.log', 'ffmpeg2pass-0.log.mbtree']:
        if os.path.exists(log_file):
            os.remove(log_file)

    return output_file


def upload_and_wait(video_path):
    """Upload video and wait for processing to complete"""
    video_file = genai.upload_file(path=video_path)
    print(f"Uploaded file: {video_file.display_name}")
    
    print("Waiting for video processing...")
    while video_file.state.name == "PROCESSING":
        print('.', end='', flush=True)
        time.sleep(10)
        video_file = genai.get_file(video_file.name)
    
    if video_file.state.name == "FAILED":
        raise ValueError(f"Video processing failed")
    
    print(f"\nVideo processing complete: {video_file.uri}")
    return video_file


# Main execution
genai.configure(api_key='AIzaSyDMOVB1XOBRwL2E86nMy8pKA8OBYsVFhOE')
model = genai.GenerativeModel('gemini-2.5-flash')

# Step 1: Compress if needed (500 MB threshold)
original_video = 'presentation.mp4'
video_to_upload = compress_if_needed(original_video, size_limit_mb=500)

# Step 2: Upload and wait for processing
video_file = upload_and_wait(video_to_upload)

# Step 3: Generate evaluation with rating out of 10
prompt = """Analyze this presentation video and evaluate the following aspects:

1. Speech Quality (clarity, pacing, tone, pronunciation, filler words)
2. Body Language and Gestures (natural movements, hand gestures, posture, confidence)
3. Eye Contact and Engagement (camera connection, audience awareness)
4. Content Delivery (organization, clarity, effectiveness)

For each category:
- Provide detailed feedback with specific observations
- Give a score out of 10

Finally, calculate an OVERALL RATING out of 10 (weighted average) with clear justification."""

response = model.generate_content([video_file, prompt])
print("\n" + "="*60)
print("PRESENTATION EVALUATION")
print("="*60)
print(response.text)

# Step 4: Clean up compressed file if it was created
if video_to_upload != original_video:
    os.remove(video_to_upload)
    print(f"\nCleaned up temporary compressed file.")
