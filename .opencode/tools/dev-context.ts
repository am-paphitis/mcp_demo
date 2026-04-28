import { tool } from "@opencode-ai/plugin"
import os from "os"
import path from "path"

async function run(command: string, cwd: string): Promise<string> {
    const proc = Bun.spawn({
        cmd: command.split(" "),
        cwd,
        stdout: "pipe",
        sterr: "pipe",
    })

    const stdout = await new Response(proc.stdout).text()
    const stderr = await new Response(proc.stderr).text()
    const exitCode = await proc.exitCode

    if (exitCode !== 0) {
        return stderr.trim()
    }

return stdout.trim()
}

export default tool({
    description:
      "Return portable local developer context: username, OS, architecture, working directory, git branch, and Python version. Use this when you need to understand the local environment before running project-specific commands.",
    args: {},

    async execute(args, context) {
        const worktree = context.worktree ?? context.directory
        const directory = context.directory

        let gitBranch = "not a git repository"
        let pythonVersion = "python not found"

        try {
            gitBranch = await run("git branch --show-current", worktree)
            if (!gitBranch) {
                gitBranch = "detached HEAD or unknown"
            }
        } catch {
            gitBranch = "not a git repository"
        }
        
        try {
            pythonVersion = await run("python --version", worktree)
        } catch {
            try {
                pythonVersion = await run("python3 --version", worktree)
            } catch {
                pythonVersion = "python not found"
            }
        }
        
        return JSON.stringify(
            {
                user: os.userInfo().username,
                platform: os.platform(),
                release: os.release(),
                architecture: os.arch(),
                homeDirectory: os.homedir(),
                workingDirectory: directory,
                worktree,
                gitBranch,
                pythonVersion,
            },
            null,
            2
        )
    },
})