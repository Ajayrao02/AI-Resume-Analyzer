"""Tests for Python NLP engine and FastAPI endpoints."""

import asyncio

import httpx

from main import app
from roles_data import PRESET_ROLES, SAMPLE_RESUME_TEXT


async def _run_all_tests() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        # 1. Health check
        res = await client.get("/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"

        # 2. Roles endpoint
        res = await client.get("/api/roles")
        assert res.status_code == 200
        body = res.json()
        assert "ai_ml_engineer" in body["roles"]
        assert len(body["sample_resume"]) > 100

        # 3. Analyze pasted resume with JD + verify skill_recommendations
        res = await client.post(
            "/api/analyze",
            data={
                "resume_text": SAMPLE_RESUME_TEXT,
                "job_description": PRESET_ROLES["ai_ml_engineer"]["description"],
            },
        )
        assert res.status_code == 200
        data = res.json()
        assert 60 <= data["ats_score"] <= 100
        assert data["contact"]["email"] == "aarav.sharma@email.com"
        assert "Python" in data["all_skills"]
        assert "React" in data["all_skills"]
        assert data["jd_match"]["has_job_description"] is True
        assert data["jd_match"]["match_percentage"] > 30
        assert len(data["jd_match"]["missing_skills"]) > 0
        assert len(data["skill_recommendations"]) > 0
        first_rec = data["skill_recommendations"][0]
        assert {"skill", "category", "priority", "reason", "how_to_add"}.issubset(first_rec.keys())

        # 4. Analyze TXT file upload
        res = await client.post(
            "/api/analyze",
            files={"file": ("resume.txt", SAMPLE_RESUME_TEXT.encode("utf-8"), "text/plain")},
            data={"preset_role": "fullstack_developer"},
        )
        assert res.status_code == 200
        data = res.json()
        assert data["filename"] == "resume.txt"
        assert data["sections"]["experience"] is True
        assert data["sections"]["skills"] is True

        # 5. Reject short input
        res = await client.post("/api/analyze", data={"resume_text": "hello"})
        assert res.status_code == 400


if __name__ == "__main__":
    asyncio.run(_run_all_tests())
    print("ALL BACKEND TESTS PASSED")
