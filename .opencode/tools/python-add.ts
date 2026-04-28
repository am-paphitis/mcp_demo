import { tool } from "@opencode-ai/plugin"
import path from "path"

export default tool({
    description: "Add two numbers in Python",
    args: {
        a: tool.schema.number().describe("The first number to add"),
        b: tool.schema.number().describe("The second number to add"),   
    },
    async execute(args, context) {
        const script = path.join(context.worktree, ".opencode/tools/add.py")
        // const result = await context.runPython(script, [args.a, args.b])
        const result = await Bun.$`python3 ${script} ${args.a} ${args.b}`.text()
        return result.trim()
    }
})