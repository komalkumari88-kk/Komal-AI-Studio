
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.rule import Rule
from rich import box


# Create a colorful terminal interface
console = Console()

# Load the API key
load_dotenv()


def create_ai_model():
    """Connect to the Groq language model."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing from your .env file."
        )

    return ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0
    )


def create_prompt():
    """Create a prompt for the selected learning style."""

    return ChatPromptTemplate.from_template(
        """
        You are a friendly Learnova.

        Explain the topic: {topic}

        Learning style: {style}

        Use simple language, clear headings,
        and helpful examples where appropriate.
        """
    )


def main():
    """Run the AI Study Buddy application."""

    console.print(
        Panel(
            "[bold cyan]Learnova[/bold cyan]\n"
            "[white]Your personal AI learning assistant[/white]",
            subtitle="[green]Powered by Groq + LangChain[/green]",
            border_style="cyan",
            box=box.DOUBLE
        )
    )

    try:
        model = create_ai_model()
        prompt = create_prompt()

        # Connect prompt and model
        chain = prompt | model

        while True:
            console.print()
            console.print(Rule(
                "[bold cyan]New Learning Session[/bold cyan]"
            ))

            topic = Prompt.ask(
                "[bold yellow]Enter a topic[/bold yellow]"
            )

            if topic.strip().lower() in {"exit", "quit"}:
                console.print(
                    "[green]Thank you for learning![/green]"
                )
                break

            if not topic.strip():
                console.print(
                    "[red]Please enter a topic.[/red]"
                )
                continue

            console.print("\n[bold]Choose a learning style:[/bold]")
            console.print("1. Simple explanation")
            console.print("2. Detailed explanation")
            console.print("3. Explain with an example")

            choice = Prompt.ask(
                "Choose 1, 2, or 3",
                choices=["1", "2", "3"],
                default="1"
            )

            styles = {
                "1": "Explain in simple words for a beginner.",
                "2": "Give a detailed explanation with key points.",
                "3": "Explain using a practical example."
            }

            with console.status(
                "[bold green]Generating your explanation...[/bold green]"
            ):
                response = chain.invoke({
                    "topic": topic,
                    "style": styles[choice]
                })

            console.print(
                Panel(
                    response.content,
                    title=f"[bold green]AI Explanation: {topic}[/bold green]",
                    border_style="green",
                    padding=(1, 2)
                )
            )

    except Exception as error:
        console.print(
            Panel(
                f"[red]{error}[/red]\n\n"
                "Check your API key, model access, "
                "and internet connection.",
                title="Something went wrong",
                border_style="red"
            )
        )


if __name__ == "__main__":
    main()