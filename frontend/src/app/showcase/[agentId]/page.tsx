import { ProtectedPage } from "@/components/protected-page";
import AgentShowcase from "@/components/agent-showcase";

type Props = {
  params: Promise<{ agentId: string }>;
};

async function ShowcaseContent({ params }: Props) {
  const { agentId } = await params;

  return (
    <AgentShowcase
      key={agentId}
      agentId={agentId}
    />
  );
}

export default function ShowcasePage({ params }: Props) {
  return (
    <ProtectedPage>
      <ShowcaseContent params={params} />
    </ProtectedPage>
  );
}