"use client";

import { useState } from "react";
import { Card } from "@/components/ui/card";
import { MessageList } from "./message-list";
import { InputArea } from "./input-area";
import { DocumentUpload } from "../upload/document-upload";
import { apiClient, SourceDocument } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Upload, X } from "lucide-react";

export interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: SourceDocument[];
  latency_ms?: number;
}

export function ChatInterface() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showUpload, setShowUpload] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSend = async (query: string) => {
    if (!query.trim() || isLoading) return;

    // Add user message
    const userMessage: Message = { role: "user", content: query };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);
    setError(null);

    try {
      const response = await apiClient.query({ query });
      
      const assistantMessage: Message = {
        role: "assistant",
        content: response.answer,
        sources: response.sources,
        latency_ms: response.latency_ms,
      };
      
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      const errorMessage =
        err instanceof Error ? err.message : "Failed to get response";
      setError(errorMessage);
      
      const errorMsg: Message = {
        role: "assistant",
        content: `Error: ${errorMessage}`,
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleUploadSuccess = (filename: string) => {
    setShowUpload(false);
    const successMessage: Message = {
      role: "assistant",
      content: `Document "${filename}" uploaded and processed successfully! You can now ask questions about it.`,
    };
    setMessages((prev) => [...prev, successMessage]);
  };

  const handleUploadError = (errorMsg: string) => {
    setError(errorMsg);
  };

  return (
    <div className="flex flex-col h-screen max-h-screen">
      {/* Header */}
      <div className="border-b p-4 flex items-center justify-between">
        <h1 className="text-2xl font-bold">RAGX</h1>
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="icon"
            onClick={() => setShowUpload(!showUpload)}
          >
            {showUpload ? <X className="h-4 w-4" /> : <Upload className="h-4 w-4" />}
          </Button>
        </div>
      </div>

      {/* Upload Section */}
      {showUpload && (
        <div className="border-b p-4">
          <DocumentUpload
            onUploadSuccess={handleUploadSuccess}
            onUploadError={handleUploadError}
          />
        </div>
      )}

      {/* Error Display */}
      {error && (
        <div className="bg-destructive/10 text-destructive p-2 text-sm text-center">
          {error}
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-hidden p-4">
        {messages.length === 0 ? (
          <div className="h-full flex items-center justify-center">
            <Card className="p-8 text-center max-w-md">
              <h2 className="text-xl font-semibold mb-2">
                Welcome to RAGX
              </h2>
              <p className="text-muted-foreground mb-4">
                Upload a document and start asking questions!
              </p>
            </Card>
          </div>
        ) : (
          <MessageList messages={messages} />
        )}
      </div>

      {/* Input Area */}
      <div className="border-t p-4">
        <InputArea onSend={handleSend} disabled={isLoading} />
        {isLoading && (
          <div className="mt-2 text-sm text-muted-foreground text-center">
            Thinking...
          </div>
        )}
      </div>
    </div>
  );
}

