import discord
import os
import requests
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

# ── Config ────────────────────────────────────────────────────────────────────
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
GITHUB_TOKEN      = os.getenv("GITHUB_TOKEN")
GITHUB_OWNER      = os.getenv("GITHUB_OWNER")
GITHUB_REPO       = os.getenv("GITHUB_REPO")

GITHUB_API = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}"
HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

# ── Bot Setup ─────────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

# ── GitHub Helpers ────────────────────────────────────────────────────────────
def trigger_workflow(workflow_file: str, inputs: dict) -> bool:
    """Trigger a GitHub Actions workflow via the API."""
    url = f"{GITHUB_API}/actions/workflows/{workflow_file}/dispatches"
    payload = {"ref": inputs.get("branch", "main"), "inputs": inputs}
    response = requests.post(url, headers=HEADERS, json=payload)
    return response.status_code == 204


def get_latest_run() -> dict | None:
    """Fetch the most recent workflow run across all workflows."""
    url = f"{GITHUB_API}/actions/runs?per_page=1"
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200:
        runs = response.json().get("workflow_runs", [])
        return runs[0] if runs else None
    return None


# ── Bot Events ────────────────────────────────────────────────────────────────
@bot.event
async def on_ready():
    print(f"✅ ChatOps Bot is online as {bot.user}")
    print(f"   Watching repo: {GITHUB_OWNER}/{GITHUB_REPO}")


# ── Commands ──────────────────────────────────────────────────────────────────
@bot.command(name="help")
async def help_command(ctx):
    embed = discord.Embed(
        title="🤖 ChatOps Bot — Available Commands",
        description="Trigger CI/CD pipelines directly from Discord!",
        color=discord.Color.blurple()
    )
    embed.add_field(
        name="!build [branch]",
        value="Run build & test pipeline.\n**Example:** `!build main`",
        inline=False
    )
    embed.add_field(
        name="!deploy [branch] [env]",
        value="Deploy app to an environment.\n**Example:** `!deploy main staging`\n**Environments:** `staging` | `production`",
        inline=False
    )
    embed.add_field(
        name="!status",
        value="Check the latest pipeline run status.",
        inline=False
    )
    embed.add_field(
        name="!rollback",
        value="Roll back to the last stable Docker image.",
        inline=False
    )
    embed.add_field(
        name="!help",
        value="Show this help message.",
        inline=False
    )
    embed.set_footer(text=f"Repo: {GITHUB_OWNER}/{GITHUB_REPO} | Powered by GitHub Actions")
    await ctx.send(embed=embed)


@bot.command(name="build")
async def build_command(ctx, branch: str = "main"):
    await ctx.send(f"🔄 Triggering **build pipeline** for branch `{branch}`...")

    success = trigger_workflow("build.yml", {"branch": branch})

    if success:
        embed = discord.Embed(
            title="✅ Build Pipeline Triggered",
            description=f"Pipeline is now running for branch `{branch}`.",
            color=discord.Color.green()
        )
        embed.add_field(name="Branch", value=f"`{branch}`", inline=True)
        embed.add_field(name="Triggered by", value=ctx.author.mention, inline=True)
        embed.add_field(
            name="📊 Monitor",
            value=f"[View on GitHub Actions](https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}/actions)",
            inline=False
        )
    else:
        embed = discord.Embed(
            title="❌ Failed to Trigger Build",
            description="Could not start the pipeline.\n**Check:** GitHub token permissions and repo name in `.env`.",
            color=discord.Color.red()
        )

    await ctx.send(embed=embed)


@bot.command(name="deploy")
async def deploy_command(ctx, branch: str = "main", env: str = "staging"):
    valid_envs = ["staging", "production"]
    if env not in valid_envs:
        await ctx.send(f"⚠️ Invalid environment `{env}`. Choose from: `staging` | `production`")
        return

    await ctx.send(f"🚀 Deploying `{branch}` → **{env}**...")

    success = trigger_workflow("deploy.yml", {"branch": branch, "environment": env})

    if success:
        color = discord.Color.gold() if env == "production" else discord.Color.green()
        embed = discord.Embed(
            title=f"✅ Deployment Triggered — {env.upper()}",
            description=f"Branch `{branch}` is being deployed to **{env}**.",
            color=color
        )
        embed.add_field(name="Branch", value=f"`{branch}`", inline=True)
        embed.add_field(name="Environment", value=f"`{env}`", inline=True)
        embed.add_field(name="Triggered by", value=ctx.author.mention, inline=True)
        embed.add_field(
            name="📊 Monitor",
            value=f"[View on GitHub Actions](https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}/actions)",
            inline=False
        )
    else:
        embed = discord.Embed(
            title="❌ Deployment Failed to Trigger",
            description="Could not start deployment. Check your GitHub token.",
            color=discord.Color.red()
        )

    await ctx.send(embed=embed)


@bot.command(name="status")
async def status_command(ctx):
    await ctx.send("🔍 Fetching latest pipeline status...")

    run = get_latest_run()

    if run:
        status     = run.get("status")
        conclusion = run.get("conclusion")
        name       = run.get("name", "Unknown Workflow")
        branch     = run.get("head_branch", "unknown")
        commit     = run.get("head_sha", "")[:7]
        actor      = run.get("triggering_actor", {}).get("login", "unknown")
        url        = run.get("html_url", "")

        if status == "completed":
            if conclusion == "success":
                color, emoji = discord.Color.green(), "✅"
            elif conclusion == "failure":
                color, emoji = discord.Color.red(), "❌"
            else:
                color, emoji = discord.Color.orange(), "⚠️"
            status_text = f"{emoji} {conclusion.upper()}"
        elif status == "in_progress":
            color, status_text = discord.Color.yellow(), "🔄 IN PROGRESS"
        else:
            color, status_text = discord.Color.light_grey(), "⏳ QUEUED"

        embed = discord.Embed(
            title=f"Pipeline: {name}",
            url=url,
            color=color
        )
        embed.add_field(name="Status",    value=status_text,     inline=True)
        embed.add_field(name="Branch",    value=f"`{branch}`",   inline=True)
        embed.add_field(name="Commit",    value=f"`{commit}`",   inline=True)
        embed.add_field(name="Actor",     value=actor,           inline=True)
        embed.add_field(name="Full Logs", value=f"[Open Logs]({url})", inline=False)
    else:
        embed = discord.Embed(
            title="❓ No Pipeline Runs Found",
            description="No runs detected. Try `!build main` first.",
            color=discord.Color.greyple()
        )

    await ctx.send(embed=embed)


@bot.command(name="rollback")
async def rollback_command(ctx):
    await ctx.send("⏪ Triggering **rollback** to last stable deployment...")

    success = trigger_workflow("deploy.yml", {"branch": "main", "environment": "rollback"})

    if success:
        embed = discord.Embed(
            title="✅ Rollback Triggered",
            description="The app is rolling back to the last stable Docker image.",
            color=discord.Color.orange()
        )
        embed.add_field(name="Triggered by", value=ctx.author.mention, inline=True)
        embed.add_field(
            name="📊 Monitor",
            value=f"[View on GitHub Actions](https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}/actions)",
            inline=False
        )
    else:
        embed = discord.Embed(
            title="❌ Rollback Failed to Trigger",
            description="Could not initiate rollback. Check your GitHub token.",
            color=discord.Color.red()
        )

    await ctx.send(embed=embed)


# ── Error Handler ─────────────────────────────────────────────────────────────
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"⚠️ Missing argument. Type `!help` to see usage.")
    elif isinstance(error, commands.CommandNotFound):
        await ctx.send(f"❓ Unknown command. Type `!help` for available commands.")
    else:
        await ctx.send(f"⚠️ Error: {str(error)}")


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not DISCORD_BOT_TOKEN:
        raise ValueError("DISCORD_BOT_TOKEN is not set in .env!")
    bot.run(DISCORD_BOT_TOKEN)
