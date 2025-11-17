"""
AI Video Generator
Creates marketing videos using Stable Diffusion, FFmpeg, and TTS
"""
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import asyncio
import uuid
from loguru import logger

try:
    from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
    import torch
    DIFFUSERS_AVAILABLE = True
except ImportError:
    DIFFUSERS_AVAILABLE = False
    logger.warning("diffusers not available")

try:
    import ffmpeg
    FFMPEG_AVAILABLE = True
except ImportError:
    FFMPEG_AVAILABLE = False
    logger.warning("ffmpeg-python not available")

try:
    from TTS.api import TTS as CoquiTTS
    COQUI_AVAILABLE = True
except ImportError:
    COQUI_AVAILABLE = False
    logger.warning("Coqui TTS not available")

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

from backend.core.config import settings


class VideoGenerator:
    """
    Generates marketing videos with AI-generated visuals and voiceover
    """

    def __init__(self):
        self.sd_pipeline = None
        self.tts_engine = None
        self.output_path = Path(settings.VIDEO_OUTPUT_PATH)
        self.image_path = Path(settings.IMAGE_OUTPUT_PATH)
        self.output_path.mkdir(parents=True, exist_ok=True)
        self.image_path.mkdir(parents=True, exist_ok=True)

    async def initialize(self):
        """Initialize Stable Diffusion and TTS models"""
        logger.info("🎬 Initializing Video Generator...")

        # Initialize Stable Diffusion
        if DIFFUSERS_AVAILABLE:
            try:
                logger.info("Loading Stable Diffusion model...")
                self.sd_pipeline = StableDiffusionPipeline.from_pretrained(
                    settings.STABLE_DIFFUSION_MODEL,
                    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                    safety_checker=None
                )

                # Optimize for speed
                self.sd_pipeline.scheduler = DPMSolverMultistepScheduler.from_config(
                    self.sd_pipeline.scheduler.config
                )

                # Move to GPU if available
                if torch.cuda.is_available():
                    self.sd_pipeline = self.sd_pipeline.to("cuda")
                    self.sd_pipeline.enable_attention_slicing()

                logger.info("✅ Stable Diffusion loaded")
            except Exception as e:
                logger.error(f"Failed to load Stable Diffusion: {str(e)}")

        # Initialize TTS
        if settings.TTS_ENGINE == "coqui" and COQUI_AVAILABLE:
            try:
                self.tts_engine = CoquiTTS(model_name="tts_models/en/ljspeech/tacotron2-DDC")
                logger.info("✅ Coqui TTS loaded")
            except Exception as e:
                logger.error(f"Failed to load Coqui TTS: {str(e)}")

        logger.info("✅ Video Generator initialized")

    async def create_marketing_video(
        self,
        script: str,
        scenes: List[Dict[str, Any]],
        duration: int = 30,
        resolution: str = "1920x1080",
        style: str = "modern",
        add_subtitles: bool = True,
        add_voiceover: bool = True,
        background_music: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create a complete marketing video

        Args:
            script: Video script/narration
            scenes: List of scene descriptions
            duration: Video duration in seconds
            resolution: Video resolution
            style: Visual style
            add_subtitles: Whether to add subtitles
            add_voiceover: Whether to add AI voiceover
            background_music: Path to background music

        Returns:
            Video metadata and file path
        """
        video_id = str(uuid.uuid4())
        logger.info(f"Creating video {video_id}: {duration}s, {len(scenes)} scenes")

        # Generate images for each scene
        scene_images = []
        for idx, scene in enumerate(scenes):
            logger.info(f"Generating scene {idx + 1}/{len(scenes)}")
            image_path = await self._generate_scene_image(
                scene.get("description", ""),
                scene_number=idx,
                video_id=video_id,
                style=style
            )
            scene_images.append({
                "image_path": image_path,
                "duration": scene.get("duration", duration / len(scenes)),
                "text": scene.get("text", "")
            })

        # Generate voiceover if requested
        audio_path = None
        if add_voiceover and script:
            logger.info("Generating voiceover...")
            audio_path = await self._generate_voiceover(script, video_id)

        # Assemble video
        logger.info("Assembling video...")
        video_path = await self._assemble_video(
            scenes=scene_images,
            audio_path=audio_path,
            video_id=video_id,
            resolution=resolution,
            add_subtitles=add_subtitles,
            background_music=background_music
        )

        # Generate thumbnail
        thumbnail_path = await self._generate_thumbnail(scene_images[0]["image_path"], video_id)

        logger.info(f"✅ Video created: {video_path}")

        return {
            "video_id": video_id,
            "video_path": str(video_path),
            "thumbnail_path": str(thumbnail_path),
            "duration": duration,
            "resolution": resolution,
            "scenes": len(scenes),
            "script": script,
            "audio_path": str(audio_path) if audio_path else None
        }

    async def create_tiktok_reel(
        self,
        topic: str,
        hook: str,
        call_to_action: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Create short-form TikTok/Reel content"""

        # Generate script
        script = f"{hook}\n\n{topic}\n\n{call_to_action}"

        # Create scenes
        scenes = [
            {
                "description": f"Eye-catching visual: {hook}",
                "duration": 2,
                "text": hook
            },
            {
                "description": f"Main content: {topic}",
                "duration": 8,
                "text": topic
            },
            {
                "description": f"Call to action: {call_to_action}",
                "duration": 2,
                "text": call_to_action
            }
        ]

        return await self.create_marketing_video(
            script=script,
            scenes=scenes,
            duration=15,
            resolution="1080x1920",  # Vertical
            style="dynamic",
            add_subtitles=True,
            add_voiceover=True
        )

    async def create_product_ad(
        self,
        product_name: str,
        product_description: str,
        key_features: List[str],
        duration: int = 30,
        **kwargs
    ) -> Dict[str, Any]:
        """Create product advertisement video"""

        # Build script
        script = f"Introducing {product_name}. {product_description}"

        # Create scenes
        scenes = [
            {
                "description": f"Hero shot of {product_name}, professional lighting",
                "duration": 3,
                "text": product_name
            }
        ]

        # Add feature scenes
        feature_duration = (duration - 6) / len(key_features)
        for feature in key_features:
            scenes.append({
                "description": f"{product_name} showcasing {feature}",
                "duration": feature_duration,
                "text": feature
            })

        # Add CTA scene
        scenes.append({
            "description": f"{product_name} with purchase call-to-action",
            "duration": 3,
            "text": "Get Yours Today!"
        })

        return await self.create_marketing_video(
            script=script,
            scenes=scenes,
            duration=duration,
            style="corporate",
            add_subtitles=True,
            add_voiceover=True
        )

    async def _generate_scene_image(
        self,
        prompt: str,
        scene_number: int,
        video_id: str,
        style: str = "modern"
    ) -> Path:
        """Generate image for a video scene using Stable Diffusion"""

        # Enhance prompt with style
        style_prompts = {
            "modern": "modern, clean, professional, high quality, 4k",
            "minimal": "minimalist, simple, elegant, clean background",
            "dynamic": "dynamic, energetic, vibrant colors, motion blur",
            "corporate": "corporate, professional, business, clean",
            "creative": "creative, artistic, unique, eye-catching"
        }

        style_addition = style_prompts.get(style, style_prompts["modern"])
        full_prompt = f"{prompt}, {style_addition}"

        output_path = self.image_path / f"{video_id}_scene_{scene_number}.png"

        if self.sd_pipeline and DIFFUSERS_AVAILABLE:
            try:
                logger.info(f"Generating image: {prompt[:50]}...")

                # Generate image
                image = self.sd_pipeline(
                    full_prompt,
                    num_inference_steps=30,
                    guidance_scale=7.5,
                    height=1080,
                    width=1920
                ).images[0]

                # Save image
                image.save(output_path)
                logger.info(f"✅ Image saved: {output_path}")

                return output_path

            except Exception as e:
                logger.error(f"Failed to generate image: {str(e)}")

        # Create placeholder image if Stable Diffusion unavailable
        return await self._create_placeholder_image(prompt, output_path)

    async def _create_placeholder_image(self, text: str, output_path: Path) -> Path:
        """Create placeholder image when Stable Diffusion unavailable"""
        try:
            from PIL import Image, ImageDraw, ImageFont

            # Create blank image
            img = Image.new('RGB', (1920, 1080), color=(73, 109, 137))
            d = ImageDraw.Draw(img)

            # Add text
            text_wrapped = text[:100]
            d.text((960, 540), text_wrapped, fill=(255, 255, 255), anchor="mm")

            img.save(output_path)
            return output_path

        except Exception as e:
            logger.error(f"Failed to create placeholder: {str(e)}")
            return output_path

    async def _generate_voiceover(self, script: str, video_id: str) -> Optional[Path]:
        """Generate voiceover audio from script"""

        output_path = self.output_path / f"{video_id}_voiceover.wav"

        # Try Coqui TTS first
        if self.tts_engine and COQUI_AVAILABLE:
            try:
                logger.info("Generating voiceover with Coqui TTS...")
                self.tts_engine.tts_to_file(
                    text=script,
                    file_path=str(output_path)
                )
                logger.info(f"✅ Voiceover generated: {output_path}")
                return output_path
            except Exception as e:
                logger.error(f"Coqui TTS failed: {str(e)}")

        # Fallback to gTTS
        if GTTS_AVAILABLE:
            try:
                logger.info("Generating voiceover with gTTS...")
                tts = gTTS(text=script, lang='en', slow=False)
                tts.save(str(output_path))
                logger.info(f"✅ Voiceover generated: {output_path}")
                return output_path
            except Exception as e:
                logger.error(f"gTTS failed: {str(e)}")

        logger.warning("No TTS engine available")
        return None

    async def _assemble_video(
        self,
        scenes: List[Dict[str, Any]],
        audio_path: Optional[Path],
        video_id: str,
        resolution: str = "1920x1080",
        add_subtitles: bool = False,
        background_music: Optional[str] = None
    ) -> Path:
        """Assemble final video from scenes and audio using FFmpeg"""

        output_path = self.output_path / f"{video_id}_final.mp4"

        if not FFMPEG_AVAILABLE:
            logger.warning("FFmpeg not available, returning first scene image")
            return scenes[0]["image_path"]

        try:
            width, height = map(int, resolution.split('x'))

            # Create video from images
            inputs = []
            for scene in scenes:
                input_stream = ffmpeg.input(str(scene["image_path"]), loop=1, t=scene["duration"])
                inputs.append(input_stream)

            # Concatenate all scenes
            if len(inputs) > 1:
                video = ffmpeg.concat(*inputs, v=1, a=0)
            else:
                video = inputs[0]

            # Scale to resolution
            video = ffmpeg.filter(video, 'scale', width, height)

            # Add audio if available
            if audio_path and audio_path.exists():
                audio = ffmpeg.input(str(audio_path))
                output = ffmpeg.output(
                    video,
                    audio,
                    str(output_path),
                    vcodec='libx264',
                    acodec='aac',
                    strict='experimental',
                    shortest=None
                )
            else:
                output = ffmpeg.output(
                    video,
                    str(output_path),
                    vcodec='libx264',
                    pix_fmt='yuv420p'
                )

            # Run FFmpeg
            ffmpeg.run(output, overwrite_output=True, quiet=True)

            logger.info(f"✅ Video assembled: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Video assembly failed: {str(e)}")
            # Return first scene as fallback
            return scenes[0]["image_path"]

    async def _generate_thumbnail(self, source_image: Path, video_id: str) -> Path:
        """Generate video thumbnail"""
        thumbnail_path = self.output_path / f"{video_id}_thumbnail.jpg"

        try:
            from PIL import Image

            img = Image.open(source_image)
            img.thumbnail((1280, 720))
            img.save(thumbnail_path, "JPEG", quality=85)

            return thumbnail_path

        except Exception as e:
            logger.error(f"Thumbnail generation failed: {str(e)}")
            return source_image

    async def add_subtitles_to_video(
        self,
        video_path: Path,
        subtitles: List[Dict[str, Any]],
        **kwargs
    ) -> Path:
        """Add subtitles to existing video"""

        if not FFMPEG_AVAILABLE:
            return video_path

        # Create SRT subtitle file
        srt_path = video_path.with_suffix('.srt')

        with open(srt_path, 'w') as f:
            for idx, sub in enumerate(subtitles, 1):
                f.write(f"{idx}\n")
                f.write(f"{sub['start_time']} --> {sub['end_time']}\n")
                f.write(f"{sub['text']}\n\n")

        # Add subtitles using FFmpeg
        output_path = video_path.with_name(f"{video_path.stem}_subtitled{video_path.suffix}")

        try:
            (
                ffmpeg
                .input(str(video_path))
                .output(str(output_path), vf=f"subtitles={srt_path}")
                .run(overwrite_output=True, quiet=True)
            )

            return output_path

        except Exception as e:
            logger.error(f"Failed to add subtitles: {str(e)}")
            return video_path


# Global instance
video_generator = VideoGenerator()
