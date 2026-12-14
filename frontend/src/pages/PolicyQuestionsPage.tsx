import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { ApiError } from "../api/client";
import { Button, Card, PageHeader } from "../components/ui";

type PolicyAnswer = {
  answer: string;
  grounded: boolean;
  citations: { id: string; path: string; quote: string }[];
};

async function askPolicy(question: string): Promise<PolicyAnswer> {
  const response = await fetch("/api/policy/questions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!response.ok) {
    throw new ApiError(response.status, "Could not load a policy answer.");
  }

  return response.json();
}

export function PolicyQuestionsPage() {
  const [question, setQuestion] = useState("");
  const result = useMutation({ mutationFn: askPolicy });

  return (
    <>
      <PageHeader title="Policy questions" subtitle="Ask about GradeMate's grading, privacy, or export rules." />
      <Card>
        <form
          className="flex flex-col gap-3 p-4"
          onSubmit={(event) => {
            event.preventDefault();
            if (question.trim() && !result.isPending) result.mutate(question.trim());
          }}
        >
          <label htmlFor="policy-question" className="font-semibold">Question</label>
          <input
            id="policy-question"
            className="rounded border border-current/20 px-3 py-2"
            maxLength={500}
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
          />
          <div>
            <Button variant="primary" type="submit" disabled={result.isPending || !question.trim()}>
              {result.isPending ? "Checking sources…" : "Check policy"}
            </Button>
          </div>
        </form>
        <div role="status" className="px-4 pb-4">
          {result.error && <p>{result.error.message}</p>}
          {result.data && <p className="whitespace-pre-wrap">{result.data.answer}</p>}
          {!!result.data?.citations.length && (
            <ul aria-label="Sources" className="mt-3 list-disc pl-6">
              {result.data.citations.map((source) => (
                <li key={source.id}>[{source.id}] {source.path}</li>
              ))}
            </ul>
          )}
        </div>
      </Card>
    </>
  );
}
