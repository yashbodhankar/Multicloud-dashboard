import asyncio

from app.core.config import settings


class TruffleHogService:
    async def scan_git_repo(self, repo_path: str) -> dict:
        process = await asyncio.create_subprocess_exec(
            settings.trufflehog_path,
            "git",
            repo_path,
            "--json",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await process.communicate()
        return {
            "return_code": process.returncode,
            "stdout": stdout.decode("utf-8", errors="ignore"),
            "stderr": stderr.decode("utf-8", errors="ignore"),
        }
