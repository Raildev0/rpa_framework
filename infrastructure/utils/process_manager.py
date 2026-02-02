"""
Менеджер процессов для закрытия приложений
"""

import psutil
import os
import signal
import time
from typing import List, Dict, Optional
import subprocess

from core.domain.interfaces import ILogger, IProcessManager


class ProcessManager(IProcessManager):
    """Менеджер для управления процессами Windows"""

    def __init__(self, logger: ILogger):
        self.logger = logger
        self.module_name = self.__class__.__name__

    def close_application(self, process_name: str) -> bool:
        """
        Закрытие приложения по имени процесса

        Args:
            process_name: Имя процесса (например, "notepad.exe")

        Returns:
            bool: True если успешно, False если нет
        """
        try:
            self.logger.info(f"Попытка закрыть процесс: {process_name}", self.module_name)

            closed_count = 0
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    # Сравниваем имена процессов
                    if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                        self._terminate_process(proc)
                        closed_count += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            if closed_count > 0:
                self.logger.info(f"Закрыто {closed_count} процессов {process_name}", self.module_name)
                return True
            else:
                self.logger.warning(f"Процесс {process_name} не найден", self.module_name)
                return False

        except Exception as e:
            self.logger.error(f"Ошибка при закрытии процесса {process_name}: {str(e)}", self.module_name)
            return False

    def _terminate_process(self, process: psutil.Process):
        """Безопасное завершение процесса"""
        try:
            # Сначала пытаемся закрыть корректно
            process.terminate()

            # Ждем завершения
            process.wait(timeout=5)

        except psutil.TimeoutExpired:
            # Если не закрылся, принудительно завершаем
            try:
                process.kill()
                process.wait(timeout=2)
            except:
                pass

    def close_applications(self, process_names: List[str]) -> Dict[str, bool]:
        """
        Закрытие нескольких приложений

        Args:
            process_names: Список имен процессов

        Returns:
            Dict[str, bool]: Результаты закрытия каждого процесса
        """
        results = {}

        for process_name in process_names:
            success = self.close_application(process_name)
            results[process_name] = success

            # Небольшая пауза между закрытием процессов
            time.sleep(0.5)

        return results

    def is_application_running(self, process_name: str) -> bool:
        """
        Проверка, запущено ли приложение

        Args:
            process_name: Имя процесса

        Returns:
            bool: True если запущено, False если нет
        """
        try:
            for proc in psutil.process_iter(['name']):
                try:
                    if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                        return True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            return False
        except Exception as e:
            self.logger.error(f"Ошибка при проверке процесса {process_name}: {str(e)}", self.module_name)
            return False

    def get_running_applications(self) -> List[Dict[str, str]]:
        """
        Получение списка запущенных приложений

        Returns:
            List[Dict[str, str]]: Список приложений с информацией
        """
        applications = []

        try:
            for proc in psutil.process_iter(['pid', 'name', 'create_time']):
                try:
                    pinfo = proc.as_dict(attrs=['pid', 'name', 'create_time', 'username'])
                    applications.append(pinfo)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            self.logger.error(f"Ошибка получения списка процессов: {str(e)}", self.module_name)

        return applications