from dataclasses import dataclass, field
from typing import List, Dict


@dataclass(frozen=True)
class StartupHighlight:
    name: str
    description: str


@dataclass(frozen=True)
class AuthorProfile:
    name: str
    email: str
    phone: str
    location: str
    linkedin: str
    tagline: str
    core_skills: List[str] = field(default_factory=list)
    data_skills: List[str] = field(default_factory=list)
    frameworks: List[str] = field(default_factory=list)
    cloud: List[str] = field(default_factory=list)
    startup_highlights: List[StartupHighlight] = field(default_factory=list)

    def as_dict(self) -> Dict[str, object]:
        profile = {
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "location": self.location,
            "linkedin": self.linkedin,
            "tagline": self.tagline,
            "core_skills": self.core_skills,
            "data_skills": self.data_skills,
            "frameworks": self.frameworks,
            "cloud": self.cloud,
            "startup_highlights": [
                {"name": highlight.name, "description": highlight.description}
                for highlight in self.startup_highlights
            ],
        }
        return profile


AUTHOR_PROFILE = AuthorProfile(
    name="Sriram Muralidharan",
    email="srirammura@gmail.com",
    phone="+1 (716)-479-8428",
    location="Hagerstown, Maryland",
    linkedin="https://www.linkedin.com/in/srirammura",
    tagline=(
        "Lead Engineer managing IoT big-data products and crafting intelligent, cloud-scale systems "
        "that turn real-world signals into actionable insight."
    ),
    core_skills=[
        "Generative AI",
        "Applied Machine Learning",
        "Python",
        "Java",
        "MLOps",
        "Large-Scale API Design",
        "Retrieval-Augmented Generation (RAG)",
        "Embedding Model Design",
    ],
    data_skills=[
        "Streaming Analytics",
        "IoT Data Engineering",
        "MySQL",
        "PostgreSQL",
        "MongoDB",
        "Kafka",
        "Redis",
        "Kusto Query Language",
        "Pandas",
        "NumPy",
        "Pinecone Vector Database",
    ],
    frameworks=[
        "TensorFlow",
        "PyTorch",
        "scikit-learn",
        "LLM APIs (OpenAI & Azure OpenAI)",
        "LangChain",
        "Quarkus",
        "Django",
        "Spring Boot",
        "Mutiny",
    ],
    cloud=["Azure", "Google Cloud Platform", "AWS"],
    startup_highlights=[
        StartupHighlight(
            name="NURSD Healthcare (Founding Engineer)",
            description=(
                "Designed the AI vision platform powering NURSD Sentry—combining TensorFlow, OpenCV, and real-time inference "
                "to verify nurse check-ins with facial recognition and geolocation."
            ),
        ),
        StartupHighlight(
            name="Electric Hydrogen",
            description=(
                "Shaped data pipelines for prototype electrolyzers, automating historian analytics with Python packages that "
                "surface actionable insights for cell research teams."
            ),
        ),
        StartupHighlight(
            name="Saarthi.ai",
            description=(
                "Scaled conversational AI infrastructure handling 10K+ concurrent chatbot interactions, orchestrating end-to-end "
                "ML workflows across Azure with real-time language understanding."
            ),
        ),
    ],
)


