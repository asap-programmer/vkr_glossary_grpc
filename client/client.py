"""
gRPC клиент для взаимодействия с сервисом глоссария
"""

import grpc
import sys
import os

# Добавляем путь к proto файлам
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import glossary_pb2
import glossary_pb2_grpc


class GlossaryClient:
    """Клиент для взаимодействия с gRPC сервисом глоссария"""

    def __init__(self, host="localhost", port=50051):
        """Инициализация клиента"""
        self.channel = grpc.insecure_channel(f"{host}:{port}")
        self.stub = glossary_pb2_grpc.GlossaryServiceStub(self.channel)

    def close(self):
        """Закрытие соединения"""
        self.channel.close()

    def create_term(self, keyword, definition, category=""):
        """Создание нового термина"""
        try:
            request = glossary_pb2.CreateTermRequest(
                keyword=keyword,
                definition=definition,
                category=category
            )
            response = self.stub.CreateTerm(request)
            return {
                "success": True,
                "term": {
                    "id": response.term.id,
                    "keyword": response.term.keyword,
                    "definition": response.term.definition,
                    "category": response.term.category,
                    "created_at": response.term.created_at,
                    "updated_at": response.term.updated_at
                },
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "error": e.details(),
                "code": e.code()
            }

    def get_term(self, keyword):
        """Получение термина по ключевому слову"""
        try:
            request = glossary_pb2.GetTermRequest(keyword=keyword)
            response = self.stub.GetTerm(request)
            return {
                "success": True,
                "term": {
                    "id": response.term.id,
                    "keyword": response.term.keyword,
                    "definition": response.term.definition,
                    "category": response.term.category,
                    "created_at": response.term.created_at,
                    "updated_at": response.term.updated_at
                }
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "error": e.details(),
                "code": e.code()
            }

    def get_all_terms(self, skip=0, limit=100, category=""):
        """Получение всех терминов"""
        try:
            request = glossary_pb2.GetAllTermsRequest(
                skip=skip,
                limit=limit,
                category=category
            )
            response = self.stub.GetAllTerms(request)
            terms = []
            for term in response.terms:
                terms.append({
                    "id": term.id,
                    "keyword": term.keyword,
                    "definition": term.definition,
                    "category": term.category,
                    "created_at": term.created_at,
                    "updated_at": term.updated_at
                })
            return {
                "success": True,
                "terms": terms,
                "total": response.total
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "error": e.details(),
                "code": e.code()
            }

    def update_term(self, keyword, definition=None, category=None):
        """Обновление термина"""
        try:
            request = glossary_pb2.UpdateTermRequest(
                keyword=keyword,
                definition=definition or "",
                category=category or ""
            )
            response = self.stub.UpdateTerm(request)
            return {
                "success": True,
                "term": {
                    "id": response.term.id,
                    "keyword": response.term.keyword,
                    "definition": response.term.definition,
                    "category": response.term.category,
                    "created_at": response.term.created_at,
                    "updated_at": response.term.updated_at
                },
                "message": response.message
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "error": e.details(),
                "code": e.code()
            }

    def delete_term(self, keyword):
        """Удаление термина"""
        try:
            request = glossary_pb2.DeleteTermRequest(keyword=keyword)
            response = self.stub.DeleteTerm(request)
            return {
                "success": True,
                "message": response.message,
                "deleted_keyword": response.deleted_keyword
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "error": e.details(),
                "code": e.code()
            }

    def get_categories(self):
        """Получение списка категорий"""
        try:
            request = glossary_pb2.GetCategoriesRequest()
            response = self.stub.GetCategories(request)
            return {
                "success": True,
                "categories": list(response.categories)
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "error": e.details(),
                "code": e.code()
            }

    def health_check(self):
        """Проверка работоспособности сервиса"""
        try:
            request = glossary_pb2.HealthCheckRequest()
            response = self.stub.HealthCheck(request)
            return {
                "success": True,
                "status": response.status,
                "service": response.service
            }
        except grpc.RpcError as e:
            return {
                "success": False,
                "error": e.details(),
                "code": e.code()
            }


def print_separator():
    """Печать разделителя"""
    print("=" * 80)


def main():
    """Демонстрация работы клиента"""
    print("Blockchain Glossary gRPC Client")
    print_separator()

    # Создание клиента
    client = GlossaryClient()

    # 1. Проверка здоровья сервиса
    print("\n1. Проверка работоспособности сервиса...")
    result = client.health_check()
    if result["success"]:
        print(f"   Статус: {result['status']}")
        print(f"   Сервис: {result['service']}")
    else:
        print(f"   Ошибка: {result['error']}")
        return

    # 2. Получение всех терминов
    print("\n2. Получение всех терминов...")
    result = client.get_all_terms(limit=5)
    if result["success"]:
        print(f"   Всего терминов: {result['total']}")
        print(f"   Показано: {len(result['terms'])}")
        for term in result['terms']:
            print(f"   - {term['keyword']}: {term['definition'][:50]}...")
    else:
        print(f"   Ошибка: {result['error']}")

    # 3. Получение конкретного термина
    print("\n3. Получение термина 'Blockchain'...")
    result = client.get_term("Blockchain")
    if result["success"]:
        term = result["term"]
        print(f"   ID: {term['id']}")
        print(f"   Ключевое слово: {term['keyword']}")
        print(f"   Определение: {term['definition'][:100]}...")
        print(f"   Категория: {term['category']}")
    else:
        print(f"   Ошибка: {result['error']}")

    # 4. Создание нового термина
    print("\n4. Создание нового термина 'gRPC'...")
    result = client.create_term(
        keyword="gRPC",
        definition="gRPC - современный высокопроизводительный RPC фреймворк с открытым исходным кодом, разработанный Google. Использует Protocol Buffers для сериализации данных и HTTP/2 для транспорта.",
        category="Технологии"
    )
    if result["success"]:
        print(f"   {result['message']}")
        print(f"   ID: {result['term']['id']}")
    else:
        print(f"   Ошибка: {result['error']}")

    # 5. Обновление термина
    print("\n5. Обновление термина 'gRPC'...")
    result = client.update_term(
        keyword="gRPC",
        definition="gRPC - современный высокопроизводительный RPC фреймворк с открытым исходным кодом, разработанный Google. Использует Protocol Buffers для сериализации данных, HTTP/2 для транспорта и поддерживает потоковую передачу данных.",
        category="Сетевые протоколы"
    )
    if result["success"]:
        print(f"   {result['message']}")
    else:
        print(f"   Ошибка: {result['error']}")

    # 6. Получение категорий
    print("\n6. Получение списка категорий...")
    result = client.get_categories()
    if result["success"]:
        print(f"   Категории ({len(result['categories'])}):")
        for cat in result['categories']:
            print(f"   - {cat}")
    else:
        print(f"   Ошибка: {result['error']}")

    # 7. Удаление термина
    print("\n7. Удаление термина 'gRPC'...")
    result = client.delete_term("gRPC")
    if result["success"]:
        print(f"   {result['message']}")
    else:
        print(f"   Ошибка: {result['error']}")

    print_separator()
    print("Демонстрация завершена!")

    # Закрытие соединения
    client.close()


if __name__ == "__main__":
    main()
