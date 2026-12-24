import vertexai
from vertexai import agent_engines

vertexai.init(project="my-project", location="europe-west1")
agent = agent_engines.get("<resource name from deployment_metadata.json>")

for event in agent.stream_query(
    user_id="sre-investigation",
    message="For the INC-2031 postmortem, fetch the checkout-latency runbook and give me its first triage step",
    run_config={"telemetry": {"capture_message_content": "SPAN_ONLY"}},
):
    print(event)
