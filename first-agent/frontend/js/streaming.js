/**
 * SSE streaming for agent execution.
 * Uses fetch() with ReadableStream to consume SSE POST responses.
 */

export async function streamAgent(agentType, message, callbacks) {
    const { onToolStart, onToolResult, onText, onDone, onError } = callbacks;

    try {
        const response = await fetch(`/api/agents/${agentType}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message }),
        });

        if (!response.ok) {
            const error = await response.text();
            onError?.(error);
            return;
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
            const { done, value } = await reader.read();

            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');

            // Keep the last incomplete line in the buffer
            buffer = lines.pop() || '';

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = line.slice(6);
                    try {
                        const event = JSON.parse(data);
                        handleEvent(event, callbacks);
                    } catch (e) {
                        console.error('Failed to parse SSE event:', e);
                    }
                }
            }
        }

        onDone?.();
    } catch (error) {
        onError?.(error.message);
    }
}

function handleEvent(event, callbacks) {
    const { onToolStart, onToolResult, onText, onDone, onError } = callbacks;

    switch (event.type) {
        case 'tool_start':
            onToolStart?.({
                name: event.name,
                input: event.input,
            });
            break;

        case 'tool_result':
            onToolResult?.({
                name: event.name,
                result: event.result,
            });
            break;

        case 'text':
            onText?.(event.content);
            break;

        case 'done':
            onDone?.(event.result);
            break;

        case 'error':
            onError?.(event.message);
            break;

        default:
            console.warn('Unknown event type:', event.type);
    }
}

export default { streamAgent };
