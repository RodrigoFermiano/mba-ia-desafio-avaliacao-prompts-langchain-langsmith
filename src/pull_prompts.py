"""
Script para fazer pull de prompts do LangSmith Prompt Hub.

Este script:
1. Conecta ao LangSmith usando credenciais do .env
2. Faz pull dos prompts do Hub
3. Salva localmente em prompts/bug_to_user_story_v1.yml

SIMPLIFICADO: Usa serialização nativa do LangChain para extrair prompts.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain import hub
from utils import save_yaml, check_env_vars, print_section_header

ROOT_DIR = Path(__file__).parent.parent
load_dotenv(ROOT_DIR / ".env")


def pull_prompts_from_langsmith():
    print_section_header("PULL DE PROMPTS DO LANGSMITH HUB")

    if not check_env_vars(["LANGSMITH_API_KEY"]):
        return False

    prompt_name = "leonanluppi/bug_to_user_story_v1"
    print(f"Fazendo pull de: {prompt_name}")

    try:
        prompt = hub.pull(prompt_name)
        print("[OK] Prompt carregado com sucesso")

        system_content = ""
        user_content = "{bug_report}"

        if hasattr(prompt, 'messages'):
            for msg in prompt.messages:
                msg_type = type(msg).__name__
                template = msg.prompt.template if hasattr(msg, 'prompt') else ""
                if 'System' in msg_type:
                    system_content = template
                elif 'Human' in msg_type:
                    user_content = template
        else:
            system_content = str(prompt)

        prompt_data = {
            "bug_to_user_story_v1": {
                "description": "Prompt inicial de baixa qualidade para converter bugs em User Stories",
                "system_prompt": system_content,
                "user_prompt": user_content,
                "version": "v1",
                "tags": ["bug-analysis", "user-story", "product-management"],
            }
        }

        output_path = str(ROOT_DIR / "prompts" / "bug_to_user_story_v1.yml")
        if save_yaml(prompt_data, output_path):
            print(f"[OK] Prompt salvo em: {output_path}")
            return True

        return False

    except Exception as e:
        print(f"[ERRO] Erro ao fazer pull: {e}")
        return False


def main():
    """Função principal"""
    success = pull_prompts_from_langsmith()
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
