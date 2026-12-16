from dotenv import load_dotenv
from crewai.flow.flow import Flow, listen, start, router
from crewai import Crew, Task

from src.agents import (
    get_researcher_agent,
    get_facebook_writer_agent,
    get_linkedin_writer_agent,
    get_reviewer_agent,
)
from src.telegram_service import (
    send_telegram_notification,
    wait_for_telegram_approval,
)

load_dotenv()

class DailyMarketingAutomationFlow(Flow):

    @start()
    def research_topics(self) -> str:
        print("\n--- [1/4] Researching B2B Tech Trends ---")
        researcher = get_researcher_agent()

        task = Task(
            description=(
                "Search the web for the most relevant and engaging topics from the last day or two "
                "for senior corporate tech decision-makers (CTOs, IT directors, team leads, IT founders). "
                "Run at most 4 targeted searches (e.g., enterprise AI & automation, cloud & cybersecurity, "
                "engineering productivity, digital transformation). Return up to 10 topics ranked best first. "
                "For each give: topic name, why it is trending, sourced facts/quotes, executive pain point, "
                "and a B2B consultancy angle. If nothing relevant is found, output exactly: "
                "NO DATA: web search returned nothing"
            ),
            expected_output="A ranked list of up to 10 concise topics with sources, or 'NO DATA: web search returned nothing'.",
            agent=researcher
        )

        crew = Crew(agents=[researcher], tasks=[task], verbose=True)
        return crew.kickoff().raw

    @listen(research_topics)
    def write_social_content(self, researched_topics: str):
        print("\n--- [2/4] Drafting Facebook & LinkedIn Posts ---")
        fb_writer = get_facebook_writer_agent()
        li_writer = get_linkedin_writer_agent()

        fb_task = Task(
            description=(
                "Using the researched topics below, pick the single most relevant topic and write a Facebook post "
                "(120-200 words) for a B2B consultancy targeting CTOs, team leads, and IT founders. "
                "Lead with a clear pain point or benefit, give one practical insight, include 2-3 hashtags, "
                "and end with an engaging question or soft CTA. Use only facts from the research. "
                "If research says NO DATA, respond with: NO DATA: research returned nothing.\n\n"
                f"Researched topics:\n{researched_topics}"
            ),
            expected_output="A ready-to-publish Facebook post (120-200 words) or 'NO DATA: research returned nothing'.",
            agent=fb_writer
        )

        li_task = Task(
            description=(
                "Using the researched topics below, write a LinkedIn post (200-300 words) for a B2B consultancy "
                "targeting senior tech leaders. Open with a strong hook, share a practical takeaway showing expertise, "
                "include 3-5 relevant hashtags, and close with a lead-generating CTA. Use only facts from the research. "
                "If research says NO DATA, respond with: NO DATA: research returned nothing.\n\n"
                f"Researched topics:\n{researched_topics}"
            ),
            expected_output="A ready-to-publish LinkedIn post (200-300 words) or 'NO DATA: research returned nothing'.",
            agent=li_writer
        )

        crew = Crew(agents=[fb_writer, li_writer], tasks=[fb_task, li_task], verbose=True)
        return crew.kickoff().tasks_output

    @listen(write_social_content)
    def review_content(self, drafts):
        print("\n--- [3/4] Reviewing & Refining Drafts ---")
        reviewer = get_reviewer_agent()

        fb_draft = drafts[0].raw
        li_draft = drafts[1].raw

        review_fb_task = Task(
            description=(
                "Review the Facebook post below for clarity, concise executive tone, clear benefit, hashtags, "
                "and CTA without unsupported claims. Repair spacing if needed."
                "If input says NO DATA, output: NO DATA: research returned nothing.\n\n"
                f"Facebook draft:\n{fb_draft}"
            ),
            expected_output="Polished Facebook post ready for human approval.",
            agent=reviewer
        )

        review_li_task = Task(
            description=(
                "Review the LinkedIn post below for executive tone, strong hook, practical takeaway, hashtags "
                "and clear CTA without invented statistics. Repair spacing if needed."
                "If input says NO DATA, output: NO DATA: research returned nothing.\n\n"
                f"LinkedIn draft:\n{li_draft}"
            ),
            expected_output="Polished LinkedIn post ready for human approval.",
            agent=reviewer
        )

        crew = Crew(agents=[reviewer], tasks=[review_fb_task, review_li_task], verbose=True)
        return crew.kickoff().tasks_output

    @listen(review_content)
    def request_approval(self, reviewed_outputs) -> str:
        print("\n--- [4/4] Sending Posts to Telegram for Human Approval ---")
        fb_post = reviewed_outputs[0].raw
        li_post = reviewed_outputs[1].raw

        message = (
            "🤖 *New B2B Social Posts Ready for Review*\n\n"
            f"*FACEBOOK POST:*\n{fb_post}\n\n"
            "-----------------------------------\n\n"
            f"*LINKEDIN POST:*\n{li_post}\n\n"
            "-----------------------------------\n"
            "Reply with *APPROVED* to publish or *REJECTED* to cancel."
        )

        send_telegram_notification(message)
        return wait_for_telegram_approval()

    @router(request_approval)
    def approval_router(self, decision: str) -> str:
        return "approved" if decision == "APPROVED" else "rejected"

    @listen("approved")
    def publish_posts(self) -> str:
        print("\n✅ Posts APPROVED by user. Proceeding to publishing...")
        send_telegram_notification("✅ *Approved!* Proceeding with publishing workflow.")
        # Call your social_publisher module here once API tokens are configured
        return "Published"

    @listen("rejected")
    def end_without_posting(self) -> str:
        print("\n❌ Posts REJECTED by user. Terminating without publishing.")
        send_telegram_notification("❌ *Rejected.* Workflow ended—nothing was published.")
        return "Rejected"

if __name__ == "__main__":
    print("\n=== STARTING LOCAL DAILY MARKETING AUTOMATION FLOW ===")
    flow = DailyMarketingAutomationFlow()
    flow.kickoff()
