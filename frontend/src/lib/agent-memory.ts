import type { AgentHistoryTurn } from "@/lib/agent-types";

export const MAX_MEMORY_TURNS = 20;
export const MAX_MEMORY_CHARS = 16000;

function limitText(text: string, maxLength: number): string {
    const chars = Array.from(text.trim());

    if (chars.length <= maxLength) {
        return chars.join("");
    }

    const suffix = "…（已截断）";

    return chars
        .slice(0, maxLength - Array.from(suffix).length)
        .join("") + suffix;
}

export function buildMemoryHistory(
    chatHistory: AgentHistoryTurn[]
): AgentHistoryTurn[] {

    const selected: AgentHistoryTurn[] = [];
    let totalChars = 0;

    for (
        let index = chatHistory.length - 1;
        index >= 0 && selected.length < MAX_MEMORY_TURNS;
        index--
    ) {
        const turn = chatHistory[index];

        const question = limitText(turn.question, 4000);
        const answer = limitText(turn.answer, 6000);

        if (!question || !answer) {
            break;
        }

        const turnChars =
            Array.from(question).length +
            Array.from(answer).length;

        if (totalChars + turnChars > MAX_MEMORY_CHARS) {
            break;
        }

        selected.push({ question, answer });
        totalChars += turnChars;
    }

    return selected.reverse();
}