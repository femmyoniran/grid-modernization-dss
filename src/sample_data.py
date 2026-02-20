"""
Grid Modernization DSS — Sample Project Data
Realistic grid modernization projects for demonstration.
"""

from src.models import Project


def load_sample_projects() -> list[Project]:
    """Return a list of realistic sample grid modernization projects."""

    projects = [
        Project(
            name="Metro AMI Deployment Phase II",
            category="Advanced Metering Infrastructure (AMI)",
            description=(
                "Deploy 450,000 advanced meters across the metro service territory, "
                "enabling real-time usage data, remote connect/disconnect, outage "
                "detection, and demand response program integration."
            ),
            capital_cost=120.0,
            annual_om_cost=8.5,
            expected_lifetime=15,
            timeline="24-36 months",
            risk_level="Medium",
            location="Metro Service Territory",
            scores={
                "reliability": 8,
                "resilience": 5,
                "decarbonization": 6,
                "equity": 7,
                "cost_effectiveness": 7,
                "regulatory_alignment": 9,
            },
        ),
        Project(
            name="Regional Battery Storage Network",
            category="Grid-Scale Battery Storage",
            description=(
                "Install 200 MW / 800 MWh of grid-scale lithium-ion battery storage "
                "across 5 substations to provide peak shaving, frequency regulation, "
                "and renewable energy time-shifting capabilities."
            ),
            capital_cost=180.0,
            annual_om_cost=6.0,
            expected_lifetime=20,
            timeline="24-36 months",
            risk_level="Medium",
            location="Regional Substations (5 sites)",
            scores={
                "reliability": 7,
                "resilience": 8,
                "decarbonization": 9,
                "equity": 5,
                "cost_effectiveness": 6,
                "regulatory_alignment": 8,
            },
        ),
        Project(
            name="Rural Distribution Automation",
            category="Distribution Automation",
            description=(
                "Automate 120 distribution feeders serving rural communities with "
                "fault location, isolation, and service restoration (FLISR) switches, "
                "reducing average outage duration by 45%."
            ),
            capital_cost=45.0,
            annual_om_cost=3.2,
            expected_lifetime=25,
            timeline="12-24 months",
            risk_level="Low",
            location="Rural Service Districts A-D",
            scores={
                "reliability": 9,
                "resilience": 7,
                "decarbonization": 3,
                "equity": 9,
                "cost_effectiveness": 8,
                "regulatory_alignment": 7,
            },
        ),
        Project(
            name="Community Microgrid Portfolio",
            category="Microgrid Development",
            description=(
                "Develop 8 community microgrids in disadvantaged communities, each "
                "with solar PV, battery storage, and smart inverters providing "
                "72 hours of islanding capability during grid outages."
            ),
            capital_cost=95.0,
            annual_om_cost=5.5,
            expected_lifetime=25,
            timeline="36-60 months",
            risk_level="High",
            location="Environmental Justice Communities",
            scores={
                "reliability": 7,
                "resilience": 10,
                "decarbonization": 8,
                "equity": 10,
                "cost_effectiveness": 5,
                "regulatory_alignment": 9,
            },
        ),
        Project(
            name="OT/IT Cybersecurity Hardening",
            category="Cybersecurity Enhancement",
            description=(
                "Implement zero-trust architecture for operational technology (OT) "
                "networks, deploy network segmentation across 30 substations, and "
                "establish a 24/7 security operations center (SOC)."
            ),
            capital_cost=35.0,
            annual_om_cost=12.0,
            expected_lifetime=10,
            timeline="12-24 months",
            risk_level="Medium",
            location="System-wide",
            scores={
                "reliability": 6,
                "resilience": 9,
                "decarbonization": 1,
                "equity": 3,
                "cost_effectiveness": 6,
                "regulatory_alignment": 8,
            },
        ),
        Project(
            name="EV Fast-Charging Corridor",
            category="EV Charging Infrastructure",
            description=(
                "Install 150 DC fast-charging stations (150 kW+) along major "
                "transportation corridors, including 40% in underserved communities, "
                "with make-ready infrastructure and grid upgrades."
            ),
            capital_cost=60.0,
            annual_om_cost=4.0,
            expected_lifetime=15,
            timeline="24-36 months",
            risk_level="Medium",
            location="Interstate Corridors I-10, I-75, I-95",
            scores={
                "reliability": 4,
                "resilience": 3,
                "decarbonization": 8,
                "equity": 8,
                "cost_effectiveness": 5,
                "regulatory_alignment": 7,
            },
        ),
        Project(
            name="Wildfire Risk Mitigation Program",
            category="Vegetation Management / Wildfire Mitigation",
            description=(
                "Deploy LiDAR-based vegetation management, covered conductors on "
                "200 miles of high-fire-risk lines, and automated Public Safety "
                "Power Shutoff (PSPS) optimization."
            ),
            capital_cost=85.0,
            annual_om_cost=9.0,
            expected_lifetime=30,
            timeline="36-60 months",
            risk_level="High",
            location="Wildland-Urban Interface Zones",
            scores={
                "reliability": 8,
                "resilience": 9,
                "decarbonization": 2,
                "equity": 6,
                "cost_effectiveness": 7,
                "regulatory_alignment": 9,
            },
        ),
        Project(
            name="DER Management System (DERMS)",
            category="Distributed Energy Resources (DER)",
            description=(
                "Implement an enterprise DERMS platform to manage 500 MW of "
                "distributed solar, 120 MW of behind-the-meter storage, and "
                "2,000 smart thermostats for virtual power plant operations."
            ),
            capital_cost=25.0,
            annual_om_cost=4.5,
            expected_lifetime=10,
            timeline="12-24 months",
            risk_level="Medium",
            location="System-wide",
            scores={
                "reliability": 7,
                "resilience": 6,
                "decarbonization": 9,
                "equity": 5,
                "cost_effectiveness": 8,
                "regulatory_alignment": 8,
            },
        ),
        Project(
            name="Transmission Line Reconductoring",
            category="Transmission Upgrades",
            description=(
                "Reconductor 80 miles of 230 kV transmission lines with advanced "
                "composite core conductors, doubling transfer capacity and reducing "
                "line losses by 30% without new right-of-way."
            ),
            capital_cost=110.0,
            annual_om_cost=2.5,
            expected_lifetime=40,
            timeline="36-60 months",
            risk_level="Low",
            location="North-South Transmission Corridor",
            scores={
                "reliability": 8,
                "resilience": 6,
                "decarbonization": 7,
                "equity": 4,
                "cost_effectiveness": 7,
                "regulatory_alignment": 6,
            },
        ),
        Project(
            name="Grid Workforce Training Academy",
            category="Workforce Development",
            description=(
                "Establish a regional training center for grid modernization "
                "workforce development, providing certifications in DER installation, "
                "cybersecurity, and advanced metering for 500 workers annually."
            ),
            capital_cost=15.0,
            annual_om_cost=6.0,
            expected_lifetime=20,
            timeline="12-24 months",
            risk_level="Low",
            location="Regional Training Center",
            scores={
                "reliability": 3,
                "resilience": 4,
                "decarbonization": 4,
                "equity": 9,
                "cost_effectiveness": 6,
                "regulatory_alignment": 7,
            },
        ),
    ]
    return projects
