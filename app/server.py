"""
gRPC сервер для сервиса глоссария
"""

import grpc
from concurrent import futures
import sys
import os
from datetime import datetime

# Добавляем путь к proto файлам
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import glossary_pb2
import glossary_pb2_grpc
from app.database import SessionLocal, engine
from app import models
from sqlalchemy.orm import Session


# Создание таблиц при старте
models.Base.metadata.create_all(bind=engine)


def init_database():
    """Инициализация базы данных начальными данными"""
    db = SessionLocal()
    try:
        existing_count = db.query(models.Term).count()
        if existing_count == 0:
            initial_terms = [
                {
                    "keyword": "Blockchain",
                    "definition": "Распределенная база данных, которая хранит информацию о транзакциях в виде цепочки блоков. Каждый блок содержит криптографическую хеш-функцию предыдущего блока, временную метку и данные транзакций.",
                    "category": "Основные понятия"
                },
                {
                    "keyword": "Consensus",
                    "definition": "Механизм достижения согласия между узлами распределенной сети относительно текущего состояния системы. Примеры: Proof of Work (PoW), Proof of Stake (PoS), Byzantine Fault Tolerance (BFT).",
                    "category": "Механизмы консенсуса"
                },
                {
                    "keyword": "Smart Contract",
                    "definition": "Программный код, который автоматически исполняется при выполнении определенных условий. Смарт-контракты хранятся и выполняются на блокчейне, обеспечивая прозрачность и неизменяемость.",
                    "category": "Технологии"
                },
                {
                    "keyword": "Ethereum",
                    "definition": "Децентрализованная платформа с открытым исходным кодом для создания смарт-контрактов и децентрализованных приложений (DApps). Использует собственную криптовалюту Ether (ETH).",
                    "category": "Платформы"
                },
                {
                    "keyword": "Hyperledger Fabric",
                    "definition": "Модульная блокчейн-платформа для корпоративного использования. Поддерживает приватные каналы, разрешенную сеть и гибкие механизмы консенсуса. Разработана Linux Foundation.",
                    "category": "Платформы"
                },
                {
                    "keyword": "TPS",
                    "definition": "Transactions Per Second - метрика производительности блокчейн-платформы, измеряющая количество транзакций, которые система может обработать за одну секунду.",
                    "category": "Метрики производительности"
                },
                {
                    "keyword": "Latency",
                    "definition": "Задержка - время, необходимое для подтверждения транзакции в блокчейн-сети. Важная метрика производительности, влияющая на пользовательский опыт.",
                    "category": "Метрики производительности"
                },
                {
                    "keyword": "Gas",
                    "definition": "Единица измерения вычислительных усилий, необходимых для выполнения операций в блокчейне Ethereum. Используется для оплаты комиссий за транзакции и выполнение смарт-контрактов.",
                    "category": "Экономика блокчейна"
                },
                {
                    "keyword": "Proof of Work",
                    "definition": "Алгоритм консенсуса, требующий от участников сети решения сложных криптографических задач для добавления новых блоков. Используется в Bitcoin, обеспечивает высокую безопасность, но энергоемкий.",
                    "category": "Механизмы консенсуса"
                },
                {
                    "keyword": "Proof of Stake",
                    "definition": "Алгоритм консенсуса, где право создания нового блока зависит от доли криптовалюты, которой владеет участник. Более энергоэффективен по сравнению с PoW.",
                    "category": "Механизмы консенсуса"
                },
                {
                    "keyword": "Sharding",
                    "definition": "Метод масштабирования блокчейна путем разделения сети на несколько подсетей (шардов), каждая из которых обрабатывает свою часть транзакций параллельно.",
                    "category": "Масштабирование"
                },
                {
                    "keyword": "Throughput",
                    "definition": "Пропускная способность - общее количество данных или транзакций, которое может быть обработано системой за определенный период времени.",
                    "category": "Метрики производительности"
                },
            ]

            for term_data in initial_terms:
                term = models.Term(**term_data)
                db.add(term)

            db.commit()
            print(f"✓ Инициализировано {len(initial_terms)} терминов в глоссарии")
        else:
            print(f"✓ База данных содержит {existing_count} терминов")
    finally:
        db.close()


def format_datetime(dt):
    """Форматирование datetime в строку"""
    if dt:
        return dt.isoformat()
    return ""


class GlossaryServicer(glossary_pb2_grpc.GlossaryServiceServicer):
    """Реализация gRPC сервиса глоссария"""

    def CreateTerm(self, request, context):
        """Создание нового термина"""
        db = SessionLocal()
        try:
            # Проверка на существование
            existing = db.query(models.Term).filter(
                models.Term.keyword.ilike(request.keyword)
            ).first()

            if existing:
                context.set_code(grpc.StatusCode.ALREADY_EXISTS)
                context.set_details(f"Термин '{request.keyword}' уже существует")
                return glossary_pb2.CreateTermResponse()

            # Валидация
            if not request.keyword or not request.keyword.strip():
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details("Ключевое слово не может быть пустым")
                return glossary_pb2.CreateTermResponse()

            if not request.definition or len(request.definition.strip()) < 10:
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details("Определение должно содержать минимум 10 символов")
                return glossary_pb2.CreateTermResponse()

            # Создание термина
            new_term = models.Term(
                keyword=request.keyword.strip(),
                definition=request.definition.strip(),
                category=request.category.strip() if request.category else None
            )
            db.add(new_term)
            db.commit()
            db.refresh(new_term)

            # Формирование ответа
            term_pb = glossary_pb2.Term(
                id=new_term.id,
                keyword=new_term.keyword,
                definition=new_term.definition,
                category=new_term.category or "",
                created_at=format_datetime(new_term.created_at),
                updated_at=format_datetime(new_term.updated_at)
            )

            return glossary_pb2.CreateTermResponse(
                term=term_pb,
                message=f"Термин '{new_term.keyword}' успешно создан"
            )

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Ошибка при создании термина: {str(e)}")
            return glossary_pb2.CreateTermResponse()
        finally:
            db.close()

    def GetTerm(self, request, context):
        """Получение термина по ключевому слову"""
        db = SessionLocal()
        try:
            term = db.query(models.Term).filter(
                models.Term.keyword.ilike(request.keyword)
            ).first()

            if not term:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details(f"Термин '{request.keyword}' не найден")
                return glossary_pb2.GetTermResponse()

            term_pb = glossary_pb2.Term(
                id=term.id,
                keyword=term.keyword,
                definition=term.definition,
                category=term.category or "",
                created_at=format_datetime(term.created_at),
                updated_at=format_datetime(term.updated_at)
            )

            return glossary_pb2.GetTermResponse(term=term_pb)

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Ошибка при получении термина: {str(e)}")
            return glossary_pb2.GetTermResponse()
        finally:
            db.close()

    def GetAllTerms(self, request, context):
        """Получение всех терминов с фильтрацией"""
        db = SessionLocal()
        try:
            query = db.query(models.Term)

            # Фильтр по категории
            if request.category:
                query = query.filter(models.Term.category == request.category)

            # Получение общего количества
            total = query.count()

            # Пагинация
            skip = request.skip if request.skip > 0 else 0
            limit = request.limit if request.limit > 0 else 100
            terms = query.offset(skip).limit(limit).all()

            # Формирование ответа
            terms_pb = []
            for term in terms:
                term_pb = glossary_pb2.Term(
                    id=term.id,
                    keyword=term.keyword,
                    definition=term.definition,
                    category=term.category or "",
                    created_at=format_datetime(term.created_at),
                    updated_at=format_datetime(term.updated_at)
                )
                terms_pb.append(term_pb)

            return glossary_pb2.GetAllTermsResponse(
                terms=terms_pb,
                total=total
            )

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Ошибка при получении терминов: {str(e)}")
            return glossary_pb2.GetAllTermsResponse()
        finally:
            db.close()

    def UpdateTerm(self, request, context):
        """Обновление существующего термина"""
        db = SessionLocal()
        try:
            term = db.query(models.Term).filter(
                models.Term.keyword.ilike(request.keyword)
            ).first()

            if not term:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details(f"Термин '{request.keyword}' не найден")
                return glossary_pb2.UpdateTermResponse()

            # Валидация
            if request.definition and len(request.definition.strip()) < 10:
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details("Определение должно содержать минимум 10 символов")
                return glossary_pb2.UpdateTermResponse()

            # Обновление полей
            if request.definition:
                term.definition = request.definition.strip()
            if request.category:
                term.category = request.category.strip()

            db.commit()
            db.refresh(term)

            # Формирование ответа
            term_pb = glossary_pb2.Term(
                id=term.id,
                keyword=term.keyword,
                definition=term.definition,
                category=term.category or "",
                created_at=format_datetime(term.created_at),
                updated_at=format_datetime(term.updated_at)
            )

            return glossary_pb2.UpdateTermResponse(
                term=term_pb,
                message=f"Термин '{term.keyword}' успешно обновлен"
            )

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Ошибка при обновлении термина: {str(e)}")
            return glossary_pb2.UpdateTermResponse()
        finally:
            db.close()

    def DeleteTerm(self, request, context):
        """Удаление термина"""
        db = SessionLocal()
        try:
            term = db.query(models.Term).filter(
                models.Term.keyword.ilike(request.keyword)
            ).first()

            if not term:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details(f"Термин '{request.keyword}' не найден")
                return glossary_pb2.DeleteTermResponse()

            keyword = term.keyword
            db.delete(term)
            db.commit()

            return glossary_pb2.DeleteTermResponse(
                message=f"Термин '{keyword}' успешно удален",
                deleted_keyword=keyword
            )

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Ошибка при удалении термина: {str(e)}")
            return glossary_pb2.DeleteTermResponse()
        finally:
            db.close()

    def GetCategories(self, request, context):
        """Получение списка всех категорий"""
        db = SessionLocal()
        try:
            categories = db.query(models.Term.category).distinct().all()
            category_list = [cat[0] for cat in categories if cat[0]]

            return glossary_pb2.GetCategoriesResponse(categories=category_list)

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Ошибка при получении категорий: {str(e)}")
            return glossary_pb2.GetCategoriesResponse()
        finally:
            db.close()

    def HealthCheck(self, request, context):
        """Проверка работоспособности сервиса"""
        return glossary_pb2.HealthCheckResponse(
            status="healthy",
            service="Blockchain Glossary gRPC Service"
        )


def serve():
    """Запуск gRPC сервера"""
    # Инициализация базы данных
    print("Инициализация базы данных...")
    init_database()

    # Создание gRPC сервера
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    glossary_pb2_grpc.add_GlossaryServiceServicer_to_server(
        GlossaryServicer(), server
    )

    # Привязка к порту
    port = "50051"
    server.add_insecure_port(f"[::]:{port}")

    # Запуск сервера
    server.start()
    print(f"✓ gRPC сервер запущен на порту {port}")
    print(f"✓ Сервис готов к приему запросов")

    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("\n✓ Сервер остановлен")
        server.stop(0)


if __name__ == "__main__":
    serve()
