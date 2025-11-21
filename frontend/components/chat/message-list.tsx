"use client";

import { ScrollArea } from "@/components/ui/scroll-area";
import { Card } from "@/components/ui/card";
import { Message } from "./chat-interface";

interface MessageListProps {
  messages: Message[];
}

export function MessageList({ messages }: MessageListProps) {
  return (
    <ScrollArea className="h-full w-full pr-4">
      <div className="space-y-4">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${
              message.role === "user" ? "justify-end" : "justify-start"
            }`}
          >
            <Card
              className={`max-w-[80%] p-4 ${
                message.role === "user"
                  ? "bg-primary text-primary-foreground"
                  : "bg-muted"
              }`}
            >
              <div className="whitespace-pre-wrap">{message.content}</div>
              {message.sources && message.sources.length > 0 && (
                <div className="mt-2 pt-2 border-t border-border/50">
                  <div className="text-xs opacity-80">
                    Sources ({message.sources.length}):
                  </div>
                  <div className="mt-1 space-y-1">
                    {message.sources.slice(0, 2).map((source, idx) => (
                      <div key={idx} className="text-xs opacity-70 truncate">
                        {source.content.substring(0, 100)}...
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {message.latency_ms && (
                <div className="mt-2 text-xs opacity-60">
                  {message.latency_ms.toFixed(0)}ms
                </div>
              )}
            </Card>
          </div>
        ))}
      </div>
    </ScrollArea>
  );
}

