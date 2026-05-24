"""
Script para fazer push de prompts otimizados ao LangSmith Prompt Hub.

Este script:
1. Lê os prompts otimizados de prompts/bug_to_user_story_v2.yml
2. Valida os prompts
3. Faz push PÚBLICO para o LangSmith Hub
4. Adiciona metadados (tags, descrição, técnicas utilizadas)

SIMPLIFICADO: Código mais limpo e direto ao ponto.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain import hub
from langchain_core.prompts import ChatPromptTemplate
from utils import load_yaml, check_env_vars, print_section_header

ROOT_DIR = Path(__file__).parent.parent
load_dotenv(ROOT_DIR / ".env")


def push_prompt_to_langsmith(prompt_name: str, prompt_data: dict) -> bool:
    """
    Faz push do prompt otimizado para o LangSmith Hub (PÚBLICO).

    Args:
        prompt_name: Nome do prompt
        prompt_data: Dados do prompt

    Returns:
        True se sucesso, False caso contrário
    """
    try:
        system_prompt = prompt_data["system_prompt"]
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "Bug Report:\n{bug_report}"),
        ])
        hub.push(prompt_name, prompt, new_repo_is_public=True)
        print(f"[OK] Prompt publicado com sucesso: {prompt_name}")
        return True
    except Exception as e:
        print(f"[ERRO] Erro ao fazer push: {e}")
        return False


def validate_prompt(prompt_data: dict) -> tuple[bool, list]:
    """
    Valida estrutura básica de um prompt (versão simplificada).

    Args:
        prompt_data: Dados do prompt

    Returns:
        (is_valid, errors) - Tupla com status e lista de erros
    """
    errors = []

    for field in ['description', 'system_prompt', 'version']:
        if field not in prompt_data:
            errors.append(f"Campo obrigatório faltando: {field}")

    system_prompt = prompt_data.get('system_prompt', '').strip()
    if not system_prompt:
        errors.append("system_prompt está vazio")
    if 'TODO' in system_prompt:
        errors.append("system_prompt contém TODOs não resolvidos")

    techniques = prompt_data.get('techniques_applied', [])
    if len(techniques) < 2:
        errors.append(f"Mínimo 2 técnicas requeridas, encontradas: {len(techniques)}")

    return (len(errors) == 0, errors)


def main():
    """Função principal"""
    print_section_header("PUSH DE PROMPTS PARA O LANGSMITH HUB")

    required_vars = ["LANGSMITH_API_KEY", "USERNAME_LANGSMITH_HUB"]
    if not check_env_vars(required_vars):
        return 1

    username = os.getenv("USERNAME_LANGSMITH_HUB")

    yaml_path = ROOT_DIR / "prompts" / "bug_to_user_story_v2.yml"
    prompt_data = load_yaml(str(yaml_path))
    if not prompt_data:
        print(f"[ERRO] Não foi possível carregar: {yaml_path}")
        return 1

    is_valid, errors = validate_prompt(prompt_data)
    if not is_valid:
        print("[ERRO] Prompt inválido:")
        for error in errors:
            print(f"   - {error}")
        return 1

    print("[OK] Prompt válido")
    print(f"   Técnicas: {', '.join(prompt_data.get('techniques_applied', []))}")

    prompt_name = f"{username}/bug_to_user_story_v2"
    success = push_prompt_to_langsmith(prompt_name, prompt_data)

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
