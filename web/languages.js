// Offline UI phrases. Each row follows the order of languageCodes.
// Keep database values, typed text and form option values independent of UI text.
const languageCodes=['en','zh','fr','it','es','ru','hi','hu','pl','nl','de'];
const nativeNames=['English','简体中文','Français','Italiano','Español','Русский','हिन्दी','Magyar','Polski','Nederlands','Deutsch'];
const amountError='Amount cannot be empty. Enter up to 12 digits and up to four decimals.';
const translations=new Map(`Dashboard|仪表盘|Tableau de bord|Panoramica|Panel|Обзор|डैशबोर्ड|Áttekintés|Pulpit|Overzicht|Übersicht
${amountError}|金额不能为空。请输入整数部分最多 12 位、小数部分最多 4 位的金额。|Le montant est obligatoire. Saisissez jusqu’à 12 chiffres avant la virgule et jusqu’à 4 décimales.|L’importo non può essere vuoto. Inserisci fino a 12 cifre intere e fino a 4 decimali.|El importe no puede estar vacío. Introduce hasta 12 dígitos enteros y hasta 4 decimales.|Сумма не может быть пустой. Введите до 12 цифр в целой части и до 4 в дробной.|राशि खाली नहीं हो सकती। दशमलव से पहले अधिकतम 12 अंक और उसके बाद अधिकतम 4 अंक दर्ज करें।|Az összeg nem maradhat üresen. Legfeljebb 12 egész számjegyet és 4 tizedesjegyet adjon meg.|Kwota nie może być pusta. Wpisz maksymalnie 12 cyfr przed przecinkiem i 4 po przecinku.|Het bedrag mag niet leeg zijn. Voer maximaal 12 cijfers voor de komma en 4 decimalen in.|Der Betrag darf nicht leer sein. Geben Sie bis zu 12 Vorkommastellen und bis zu 4 Nachkommastellen ein.
Currencies|货币|Devises|Valute|Monedas|Валюты|मुद्राएँ|Pénznemek|Waluty|Valuta’s|Währungen
Active currency|当前货币|Devise active|Valuta attiva|Moneda activa|Активная валюта|सक्रिय मुद्रा|Aktív pénznem|Aktywna waluta|Actieve valuta|Aktive Währung
Only|仅此货币|Uniquement|Solo|Solo|Только|केवल|Csak|Tylko|Alleen|Nur
Transactions|交易|Transactions|Transazioni|Transacciones|Операции|लेनदेन|Tranzakciók|Transakcje|Transacties|Transaktionen
Accounts|账户|Comptes|Conti|Cuentas|Счета|खाते|Számlák|Konta|Rekeningen|Konten
Income|收入|Revenus|Entrate|Ingresos|Доходы|आय|Bevétel|Przychody|Inkomsten|Einnahmen
Expenses|支出|Dépenses|Spese|Gastos|Расходы|खर्च|Kiadások|Wydatki|Uitgaven|Ausgaben
Categories|类别|Catégories|Categorie|Categorías|Категории|श्रेणियाँ|Kategóriák|Kategorie|Categorieën|Kategorien
Analytics|分析|Analyse|Analisi|Análisis|Аналитика|विश्लेषण|Elemzés|Analizy|Analyse|Analyse
Reports|报表|Rapports|Report|Informes|Отчёты|रिपोर्ट|Jelentések|Raporty|Rapporten|Berichte
Settings|设置|Paramètres|Impostazioni|Configuración|Настройки|सेटिंग्स|Beállítások|Ustawienia|Instellingen|Einstellungen
Backups|备份|Sauvegardes|Backup|Copias de seguridad|Резервные копии|बैकअप|Mentések|Kopie zapasowe|Back-ups|Sicherungen
Language|语言|Langue|Lingua|Idioma|Язык|भाषा|Nyelv|Język|Taal|Sprache
Undo last change|撤销上次更改|Annuler la modification|Annulla modifica|Deshacer cambio|Отменить изменение|पिछला बदलाव हटाएँ|Visszavonás|Cofnij zmianę|Wijziging ongedaan maken|Änderung rückgängig
Dark mode|深色模式|Mode sombre|Modalità scura|Modo oscuro|Тёмная тема|डार्क मोड|Sötét mód|Tryb ciemny|Donkere modus|Dunkler Modus
Light mode|浅色模式|Mode clair|Modalità chiara|Modo claro|Светлая тема|लाइट मोड|Világos mód|Tryb jasny|Lichte modus|Heller Modus
Collapse sidebar|收起侧栏|Réduire le menu|Riduci menu|Contraer menú|Свернуть меню|मेनू समेटें|Menü összecsukása|Zwiń menu|Menu inklappen|Menü einklappen
Demo data|演示数据|Démo|Dati demo|Datos de ejemplo|Демоданные|डेमो डेटा|Mintaadatok|Dane demo|Demogegevens|Demodaten
Local data|本地数据|Données locales|Dati locali|Datos locales|Локальные данные|स्थानीय डेटा|Helyi adatok|Dane lokalne|Lokale gegevens|Lokale Daten
Today|今天|Aujourd’hui|Oggi|Hoy|Сегодня|आज|Ma|Dzisiaj|Vandaag|Heute
This week|本周|Cette semaine|Questa settimana|Esta semana|Эта неделя|इस सप्ताह|Ezen a héten|Ten tydzień|Deze week|Diese Woche
This month|本月|Ce mois-ci|Questo mese|Este mes|Этот месяц|इस महीने|Ebben a hónapban|Ten miesiąc|Deze maand|Dieser Monat
This quarter|本季度|Ce trimestre|Questo trimestre|Este trimestre|Этот квартал|इस तिमाही|Ez a negyedév|Ten kwartał|Dit kwartaal|Dieses Quartal
This year|今年|Cette année|Quest’anno|Este año|Этот год|इस वर्ष|Idén|Ten rok|Dit jaar|Dieses Jahr
Last 7 days|过去7天|7 derniers jours|Ultimi 7 giorni|Últimos 7 días|Последние 7 дней|पिछले 7 दिन|Utolsó 7 nap|Ostatnie 7 dni|Afgelopen 7 dagen|Letzte 7 Tage
Last 30 days|过去30天|30 derniers jours|Ultimi 30 giorni|Últimos 30 días|Последние 30 дней|पिछले 30 दिन|Utolsó 30 nap|Ostatnie 30 dni|Afgelopen 30 dagen|Letzte 30 Tage
Last 12 months|过去12个月|12 derniers mois|Ultimi 12 mesi|Últimos 12 meses|Последние 12 месяцев|पिछले 12 महीने|Utolsó 12 hónap|Ostatnie 12 miesięcy|Afgelopen 12 maanden|Letzte 12 Monate
All time|全部时间|Tout l’historique|Sempre|Todo el historial|За всё время|सभी तिथियाँ|Teljes időszak|Cały okres|Altijd|Gesamter Zeitraum
Custom dates|自定义日期|Dates personnalisées|Date personalizzate|Fechas personalizadas|Выбрать даты|तिथियाँ चुनें|Egyéni dátumok|Własne daty|Eigen datums|Eigener Zeitraum
From|从|De|Da|De|От|से|Forrás|Od|Van|Von
To|至|Vers|A|A|В|को|Cél|Do|Naar|An
Through|截至|Au|Fino al|Hasta|По|तक|Vége|Do|Tot en met|Bis
Total balance|总余额|Solde total|Saldo totale|Saldo total|Общий баланс|कुल शेष|Teljes egyenleg|Łączne saldo|Totaal saldo|Gesamtsaldo
Recent transactions|最近交易|Transactions récentes|Transazioni recenti|Transacciones recientes|Последние операции|हाल के लेनदेन|Legutóbbi tranzakciók|Ostatnie transakcje|Recente transacties|Letzte Transaktionen
All transactions|全部交易|Toutes les transactions|Tutte le transazioni|Todas las transacciones|Все операции|सभी लेनदेन|Összes tranzakció|Wszystkie transakcje|Alle transacties|Alle Transaktionen
View all →|查看全部 →|Tout voir →|Vedi tutto →|Ver todo →|Показать все →|सभी देखें →|Mind →|Pokaż wszystkie →|Alles zien →|Alle anzeigen →
Transfers and exchanges|转账与换汇|Virements et change|Trasferimenti e cambi|Transferencias y cambios|Переводы и обмен|अंतरण और विनिमय|Átutalás és váltás|Przelewy i wymiana|Overboekingen en wissels|Überweisungen und Währungswechsel
Between accounts|账户间转账|Entre comptes|Tra conti|Entre cuentas|Между счетами|खातों के बीच|Számlák között|Między kontami|Tussen rekeningen|Zwischen Konten
Transaction summary|交易汇总|Résumé des transactions|Riepilogo transazioni|Resumen de transacciones|Сводка операций|लेनदेन सारांश|Tranzakciók összesítése|Podsumowanie transakcji|Transactieoverzicht|Transaktionsübersicht
Show transactions|显示交易|Voir les transactions|Mostra transazioni|Ver transacciones|Показать операции|लेनदेन दिखाएँ|Tranzakciók mutatása|Pokaż transakcje|Transacties tonen|Transaktionen anzeigen
Net received|净收款|Net reçu|Netto ricevuto|Neto recibido|Получено за вычетом переводов|शुद्ध प्राप्ति|Nettó beérkezés|Otrzymano netto|Netto ontvangen|Netto erhalten
Converted from|换出|Converti depuis|Convertito da|Convertido desde|Обменено из|से बदला गया|Átváltva innen|Wymieniono z|Omgewisseld van|Gewechselt aus
Converted to|换入|Converti en|Convertito in|Convertido a|Обменено в|में बदला गया|Átváltva erre|Wymieniono na|Omgewisseld naar|Gewechselt in
No internal transfers|暂无内部转账|Aucun virement interne|Nessun trasferimento interno|Sin transferencias internas|Нет внутренних переводов|कोई आंतरिक अंतरण नहीं|Nincs belső átutalás|Brak przelewów wewnętrznych|Geen interne overboekingen|Keine internen Überweisungen
No net transfers|净转账为零|Solde des virements nul|Saldo trasferimenti zero|Saldo de transferencias cero|Итог переводов нулевой|शुद्ध अंतरण शून्य|Nettó átutalás nulla|Saldo przelewów zerowe|Netto nul|Keine Nettobeträge
No outgoing exchanges|暂无换出|Aucune conversion sortante|Nessun cambio in uscita|Sin cambios salientes|Нет исходящих обменов|कोई जावक विनिमय नहीं|Nincs kimenő váltás|Brak wymian wychodzących|Geen uitgaande wissels|Keine ausgehenden Wechsel
No incoming exchanges|暂无换入|Aucune conversion entrante|Nessun cambio in entrata|Sin cambios entrantes|Нет входящих обменов|कोई आवक विनिमय नहीं|Nincs bejövő váltás|Brak wymian przychodzących|Geen inkomende wissels|Keine eingehenden Wechsel
Add account|添加账户|Ajouter un compte|Aggiungi conto|Añadir cuenta|Добавить счёт|खाता जोड़ें|Új számla|Dodaj konto|Rekening toevoegen|Konto hinzufügen
Add currency|添加货币|Ajouter une devise|Aggiungi valuta|Añadir moneda|Добавить валюту|मुद्रा जोड़ें|Pénznem hozzáadása|Dodaj walutę|Valuta toevoegen|Währung hinzufügen
Currency code|货币代码|Code devise|Codice valuta|Código de moneda|Код валюты|मुद्रा कोड|Pénznemkód|Kod waluty|Valutacode|Währungscode
Decimal places|小数位数|Décimales|Decimali|Decimales|Знаков после запятой|दशमलव स्थान|Tizedesjegyek|Miejsca dziesiętne|Decimalen|Dezimalstellen
Account name|账户名称|Nom du compte|Nome conto|Nombre de cuenta|Название счёта|खाते का नाम|Számla neve|Nazwa konta|Rekeningnaam|Kontoname
Account opening|开户|Ouverture de compte|Apertura conto|Apertura de cuenta|Открытие счёта|खाता खोलना|Számlanyitás|Otwarcie konta|Rekening geopend|Kontoeröffnung
Opening balance|期初余额|Solde initial|Saldo iniziale|Saldo inicial|Начальный баланс|आरंभिक शेष|Nyitóegyenleg|Saldo początkowe|Beginsaldo|Anfangssaldo
Delete account|删除账户|Supprimer le compte|Elimina conto|Eliminar cuenta|Удалить счёт|खाता हटाएँ|Számla törlése|Usuń konto|Rekening verwijderen|Konto löschen
Reopen account|重新启用账户|Rouvrir le compte|Riapri conto|Reabrir cuenta|Восстановить счёт|खाता फिर खोलें|Számla újranyitása|Przywróć konto|Rekening heropenen|Konto wieder öffnen
Deleted accounts|已删除账户|Comptes supprimés|Conti eliminati|Cuentas eliminadas|Удалённые счета|हटाए गए खाते|Törölt számlák|Usunięte konta|Verwijderde rekeningen|Gelöschte Konten
Reopen|恢复|Rouvrir|Riapri|Reabrir|Восстановить|फिर खोलें|Újranyitás|Przywróć|Heropenen|Wieder öffnen
View history →|查看历史 →|Historique →|Cronologia →|Ver historial →|История →|इतिहास →|Előzmények →|Historia →|Geschiedenis →|Verlauf →
Add transaction|添加交易|Ajouter une transaction|Aggiungi transazione|Añadir transacción|Добавить операцию|लेनदेन जोड़ें|Új tranzakció|Dodaj transakcję|Transactie toevoegen|Transaktion hinzufügen
Add more transactions|继续添加交易|Ajouter une autre transaction|Aggiungi un’altra transazione|Añadir otra transacción|Добавить ещё операцию|और लेनदेन जोड़ें|További tranzakció|Dodaj kolejną transakcję|Nog een transactie toevoegen|Weitere Transaktion hinzufügen
Edit transaction|编辑交易|Modifier la transaction|Modifica transazione|Editar transacción|Изменить операцию|लेनदेन बदलें|Tranzakció módosítása|Edytuj transakcję|Transactie bewerken|Transaktion bearbeiten
Remove transaction|删除交易|Supprimer la transaction|Elimina transazione|Eliminar transacción|Удалить операцию|लेनदेन हटाएँ|Tranzakció törlése|Usuń transakcję|Transactie verwijderen|Transaktion löschen
Type|类型|Type|Tipo|Tipo|Тип|प्रकार|Típus|Typ|Type|Typ
Account|账户|Compte|Conto|Cuenta|Счёт|खाता|Számla|Konto|Rekening|Konto
From account|来源账户|Compte source|Conto di origine|Cuenta de origen|Со счёта|स्रोत खाता|Forrásszámla|Z konta|Van rekening|Quellkonto
To account|目标账户|Compte destinataire|Conto destinatario|Cuenta de destino|На счёт|गंतव्य खाता|Célszámla|Na konto|Naar rekening|Zielkonto
Description|描述|Description|Descrizione|Descripción|Описание|विवरण|Leírás|Opis|Omschrijving|Beschreibung
Category|类别|Catégorie|Categoria|Categoría|Категория|श्रेणी|Kategória|Kategoria|Categorie|Kategorie
Select category|选择类别|Choisir une catégorie|Scegli categoria|Elegir categoría|Выберите категорию|श्रेणी चुनें|Kategória választása|Wybierz kategorię|Kies categorie|Kategorie wählen
Amount|金额|Montant|Importo|Importe|Сумма|राशि|Összeg|Kwota|Bedrag|Betrag
Net income|净收入|Revenu net|Entrate nette|Ingreso neto|Чистый доход|शुद्ध आय|Nettó bevétel|Przychód netto|Netto-inkomen|Nettoeinkommen
Signed change|调整金额（正负）|Variation signée|Variazione con segno|Cambio con signo|Изменение со знаком|बदलाव (+/−)|Előjeles változás|Zmiana ze znakiem|Wijziging (+/−)|Änderung (+/−)
Amount sent|转出金额|Montant envoyé|Importo inviato|Importe enviado|Отправлено|भेजी गई राशि|Küldött összeg|Wysłana kwota|Verzonden bedrag|Gesendeter Betrag
Amount received|到账金额|Montant reçu|Importo ricevuto|Importe recibido|Получено|प्राप्त राशि|Kapott összeg|Otrzymana kwota|Ontvangen bedrag|Erhaltener Betrag
Date|日期|Date|Data|Fecha|Дата|तारीख|Dátum|Data|Datum|Datum
Transfer|转账|Virement|Trasferimento|Transferencia|Перевод|अंतरण|Átutalás|Przelew|Overboeking|Überweisung
Currency exchange|货币兑换|Change|Cambio valuta|Cambio de moneda|Обмен валюты|मुद्रा विनिमय|Pénzváltás|Wymiana walut|Valutawissel|Währungswechsel
Balance adjustment|余额调整|Ajustement du solde|Rettifica saldo|Ajuste de saldo|Корректировка баланса|शेष समायोजन|Egyenlegkorrekció|Korekta salda|Saldocorrectie|Saldokorrektur
Merchant or payer|商户或付款人|Commerçant ou payeur|Esercente o pagatore|Comercio o pagador|Продавец или плательщик|व्यापारी या भुगतानकर्ता|Kereskedő vagy fizető|Sprzedawca lub płatnik|Winkel of betaler|Händler oder Zahler
Location|地点|Lieu|Luogo|Ubicación|Место|स्थान|Hely|Lokalizacja|Locatie|Ort
Receipt|收据|Reçu|Ricevuta|Recibo|Чек|रसीद|Bizonylat|Paragon|Bon|Beleg
Possible duplicate|可能重复|Doublon possible|Possibile duplicato|Posible duplicado|Возможный дубликат|संभावित दोहराव|Lehetséges ismétlés|Możliwy duplikat|Mogelijk dubbel|Mögliches Duplikat
Save|保存|Enregistrer|Salva|Guardar|Сохранить|सहेजें|Mentés|Zapisz|Opslaan|Speichern
Confirm|确认|Confirmer|Conferma|Confirmar|Подтвердить|पुष्टि करें|Megerősítés|Potwierdź|Bevestigen|Bestätigen
Copy|复制|Copier|Copia|Copiar|Копировать|कॉपी करें|Másolás|Kopiuj|Kopiëren|Kopieren
Edit|编辑|Modifier|Modifica|Editar|Изменить|बदलें|Szerkesztés|Edytuj|Bewerken|Bearbeiten
Delete|删除|Supprimer|Elimina|Eliminar|Удалить|हटाएँ|Törlés|Usuń|Verwijderen|Löschen
Close|关闭|Fermer|Chiudi|Cerrar|Закрыть|बंद करें|Bezárás|Zamknij|Sluiten|Schließen
Retry|重试|Réessayer|Riprova|Reintentar|Повторить|पुनः प्रयास|Újra|Ponów|Opnieuw|Erneut versuchen
Search|搜索|Rechercher|Cerca|Buscar|Поиск|खोजें|Keresés|Szukaj|Zoeken|Suchen
All types|全部类型|Tous les types|Tutti i tipi|Todos los tipos|Все типы|सभी प्रकार|Minden típus|Wszystkie typy|Alle typen|Alle Typen
All accounts|全部账户|Tous les comptes|Tutti i conti|Todas las cuentas|Все счета|सभी खाते|Minden számla|Wszystkie konta|Alle rekeningen|Alle Konten
All categories|全部类别|Toutes les catégories|Tutte le categorie|Todas las categorías|Все категории|सभी श्रेणियाँ|Minden kategória|Wszystkie kategorie|Alle categorieën|Alle Kategorien
Newest|最新|Plus récentes|Più recenti|Más recientes|Сначала новые|सबसे नए|Legújabb|Najnowsze|Nieuwste|Neueste
Oldest|最早|Plus anciennes|Meno recenti|Más antiguas|Сначала старые|सबसे पुराने|Legrégebbi|Najstarsze|Oudste|Älteste
Largest|金额从大到小|Montant décroissant|Importo decrescente|Mayor importe|Сначала крупные|सबसे बड़े|Legnagyobb|Największe|Grootste|Größte
Smallest|金额从小到大|Montant croissant|Importo crescente|Menor importe|Сначала мелкие|सबसे छोटे|Legkisebb|Najmniejsze|Kleinste|Kleinste
Edit selected|编辑所选|Modifier la sélection|Modifica selezione|Editar selección|Изменить выбранные|चयन बदलें|Kijelöltek módosítása|Edytuj wybrane|Selectie bewerken|Auswahl bearbeiten
Dashboard widgets|仪表盘组件|Widgets du tableau|Widget del pannello|Widgets del panel|Виджеты|डैशबोर्ड विजेट|Áttekintő elemek|Widżety pulpitu|Dashboardwidgets|Übersichtselemente
Balance history|余额历史|Historique du solde|Cronologia saldo|Historial de saldo|История баланса|शेष इतिहास|Egyenlegtörténet|Historia salda|Saldoverloop|Saldoverlauf
Show all widgets|显示全部组件|Tout afficher|Mostra tutto|Mostrar todo|Показать все|सभी दिखाएँ|Mind mutatása|Pokaż wszystkie|Alles tonen|Alle anzeigen
Preferences|偏好设置|Préférences|Preferenze|Preferencias|Параметры|प्राथमिकताएँ|Beállítások|Preferencje|Voorkeuren|Einstellungen
Theme|主题|Thème|Tema|Tema|Тема|थीम|Téma|Motyw|Thema|Design
Default currency|默认货币|Devise par défaut|Valuta predefinita|Moneda predeterminada|Валюта по умолчанию|डिफ़ॉल्ट मुद्रा|Alapértelmezett pénznem|Domyślna waluta|Standaardvaluta|Standardwährung
Encrypted backups|加密备份|Sauvegardes chiffrées|Backup cifrati|Copias cifradas|Зашифрованные копии|एन्क्रिप्टेड बैकअप|Titkosított mentések|Zaszyfrowane kopie|Versleutelde back-ups|Verschlüsselte Sicherungen
Back up now|立即备份|Sauvegarder|Crea backup|Hacer copia|Создать копию|बैकअप लें|Mentés most|Utwórz kopię|Back-up maken|Jetzt sichern
Restore|恢复|Restaurer|Ripristina|Restaurar|Восстановить|बहाल करें|Visszaállítás|Przywróć|Herstellen|Wiederherstellen
Add category|添加类别|Ajouter une catégorie|Aggiungi categoria|Añadir categoría|Добавить категорию|श्रेणी जोड़ें|Új kategória|Dodaj kategorię|Categorie toevoegen|Kategorie hinzufügen
Name|名称|Nom|Nome|Nombre|Название|नाम|Név|Nazwa|Naam|Name
Parent|上级类别|Catégorie parente|Categoria principale|Categoría principal|Родительская категория|मूल श्रेणी|Szülőkategória|Kategoria nadrzędna|Hoofdcategorie|Oberkategorie
Top level|顶级|Niveau supérieur|Livello principale|Nivel superior|Верхний уровень|शीर्ष स्तर|Felső szint|Poziom główny|Hoofdniveau|Oberste Ebene
rename|重命名|Renommer|Rinomina|Renombrar|Переименовать|नाम बदलें|Átnevezés|Zmień nazwę|Hernoemen|Umbenennen
merge|合并|Fusionner|Unisci|Combinar|Объединить|मिलाएँ|Egyesítés|Scal|Samenvoegen|Zusammenführen
archive|归档|Archiver|Archivia|Archivar|В архив|संग्रह करें|Archiválás|Archiwizuj|Archiveren|Archivieren
Add plan|添加计划|Ajouter un plan|Aggiungi piano|Añadir plan|Добавить план|योजना जोड़ें|Új terv|Dodaj plan|Plan toevoegen|Plan hinzufügen
Sources|来源|Sources|Fonti|Fuentes|Источники|स्रोत|Források|Źródła|Bronnen|Quellen
Spending categories|支出类别|Catégories de dépenses|Categorie di spesa|Categorías de gastos|Категории расходов|खर्च श्रेणियाँ|Kiadási kategóriák|Kategorie wydatków|Uitgavencategorieën|Ausgabenkategorien
Planned payments|计划付款|Paiements prévus|Pagamenti previsti|Pagos previstos|Плановые платежи|नियोजित भुगतान|Tervezett fizetések|Planowane płatności|Geplande betalingen|Geplante Zahlungen
Posted activity|已入账活动|Opérations enregistrées|Movimenti registrati|Movimientos registrados|Проведённые операции|दर्ज लेनदेन|Könyvelt tételek|Zaksięgowane operacje|Geboekte transacties|Gebuchte Vorgänge
All schedules|全部计划|Tous les échéanciers|Tutte le scadenze|Todos los planes|Все планы|सभी योजनाएँ|Összes ütemezés|Wszystkie plany|Alle schema’s|Alle Zeitpläne
Set end|设置结束日期|Fixer la fin|Imposta fine|Fijar fin|Задать конец|अंत तय करें|Lezárás|Ustaw koniec|Einde instellen|Ende festlegen
Receive|收款|Encaisser|Incassa|Cobrar|Получить|प्राप्त करें|Bevételezés|Odbierz|Ontvangen|Empfangen
Pay|付款|Payer|Paga|Pagar|Оплатить|भुगतान करें|Fizetés|Zapłać|Betalen|Bezahlen
Repeat|重复|Répéter|Ripeti|Repetir|Повторять|दोहराएँ|Ismétlés|Powtarzaj|Herhalen|Wiederholen
once|一次|Une fois|Una volta|Una vez|Однократно|एक बार|Egyszer|Jednorazowo|Eenmalig|Einmalig
weekly|每周|Chaque semaine|Ogni settimana|Semanal|Еженедельно|साप्ताहिक|Hetente|Co tydzień|Wekelijks|Wöchentlich
monthly|每月|Chaque mois|Ogni mese|Mensual|Ежемесячно|मासिक|Havonta|Co miesiąc|Maandelijks|Monatlich
yearly|每年|Chaque année|Ogni anno|Anual|Ежегодно|वार्षिक|Évente|Co rok|Jaarlijks|Jährlich
Expected net amount|预计净额|Montant net prévu|Netto previsto|Neto previsto|Ожидаемая сумма|अपेक्षित शुद्ध राशि|Várt nettó összeg|Oczekiwana kwota netto|Verwacht nettobedrag|Erwarteter Nettobetrag
First due date|首次到期日|Première échéance|Prima scadenza|Primer vencimiento|Первая дата|पहली देय तिथि|Első esedékesség|Pierwszy termin|Eerste vervaldatum|Erste Fälligkeit
Monthly history|月度历史|Historique mensuel|Cronologia mensile|Historial mensual|История по месяцам|मासिक इतिहास|Havi előzmények|Historia miesięczna|Maandoverzicht|Monatsverlauf
Monthly cash flow|月度现金流|Flux mensuels|Flusso mensile|Flujo mensual|Денежный поток по месяцам|मासिक नकदी प्रवाह|Havi pénzáram|Miesięczne przepływy|Maandelijkse kasstroom|Monatlicher Geldfluss
Spending by category|分类支出|Dépenses par catégorie|Spese per categoria|Gastos por categoría|Расходы по категориям|श्रेणी अनुसार खर्च|Kiadások kategóriánként|Wydatki według kategorii|Uitgaven per categorie|Ausgaben nach Kategorie
Income by source|收入来源|Revenus par source|Entrate per fonte|Ingresos por fuente|Доходы по источникам|स्रोत अनुसार आय|Bevétel forrásonként|Przychody według źródeł|Inkomsten per bron|Einnahmen nach Quelle
Month|月份|Mois|Mese|Mes|Месяц|महीना|Hónap|Miesiąc|Maand|Monat
Savings|储蓄|Épargne|Risparmi|Ahorro|Сбережения|बचत|Megtakarítás|Oszczędności|Spaargeld|Ersparnisse
Income less spending|收入减支出|Revenus moins dépenses|Entrate meno spese|Ingresos menos gastos|Доходы минус расходы|आय घटा खर्च|Bevétel mínusz kiadás|Przychody minus wydatki|Inkomsten min uitgaven|Einnahmen minus Ausgaben
Closing balance|期末余额|Solde final|Saldo finale|Saldo final|Конечный баланс|अंतिम शेष|Záróegyenleg|Saldo końcowe|Eindsaldo|Endsaldo
Balance change|余额变化|Variation du solde|Variazione saldo|Cambio de saldo|Изменение баланса|शेष में बदलाव|Egyenlegváltozás|Zmiana salda|Saldowijziging|Saldoänderung
Cash and savings|现金与储蓄|Liquidités et épargne|Liquidità e risparmi|Efectivo y ahorro|Деньги и сбережения|नकदी और बचत|Pénz és megtakarítás|Gotówka i oszczędności|Geld en spaargeld|Geld und Ersparnisse
Export monthly CSV|导出月度 CSV|Exporter le CSV mensuel|Esporta CSV mensile|Exportar CSV mensual|Экспорт CSV за месяц|मासिक CSV निर्यात|Havi CSV exportálása|Eksportuj miesięczny CSV|Maand-CSV exporteren|Monats-CSV exportieren
Closing balances by account|账户期末余额|Soldes finaux par compte|Saldi finali per conto|Saldos finales por cuenta|Итог по счетам|खातों का अंतिम शेष|Záróegyenleg számlánként|Salda końcowe kont|Eindsaldo per rekening|Endsalden nach Konto
No transactions in this period.|此期间无交易。|Aucune transaction sur cette période.|Nessuna transazione nel periodo.|Sin transacciones en este período.|Нет операций за период.|इस अवधि में कोई लेनदेन नहीं।|Nincs tranzakció ebben az időszakban.|Brak transakcji w tym okresie.|Geen transacties in deze periode.|Keine Transaktionen in diesem Zeitraum.
Average per day|日均|Moyenne quotidienne|Media giornaliera|Media diaria|В среднем за день|दैनिक औसत|Napi átlag|Średnia dzienna|Dagelijks gemiddelde|Tagesdurchschnitt
Average per week|周均|Moyenne hebdomadaire|Media settimanale|Media semanal|В среднем за неделю|साप्ताहिक औसत|Heti átlag|Średnia tygodniowa|Weekgemiddelde|Wochendurchschnitt
Average per month|月均|Moyenne mensuelle|Media mensile|Media mensual|В среднем за месяц|मासिक औसत|Havi átlag|Średnia miesięczna|Maandgemiddelde|Monatsdurchschnitt
Average per year|年均|Moyenne annuelle|Media annuale|Media anual|В среднем за год|वार्षिक औसत|Éves átlag|Średnia roczna|Jaargemiddelde|Jahresdurchschnitt
Change from previous period|与上期相比|Évolution sur la période|Variazione dal periodo precedente|Cambio frente al período anterior|Изменение за период|पिछली अवधि से बदलाव|Változás az előző időszakhoz képest|Zmiana względem poprzedniego okresu|Verschil met vorige periode|Änderung zur Vorperiode
Due in this period|本期应付或应收|Échéances de la période|In scadenza nel periodo|Vence en este período|К оплате за период|इस अवधि में देय|Esedékes összeg|Do zapłaty w okresie|Vervalt deze periode|In diesem Zeitraum fällig
Received against these plans|计划已收款|Montants reçus|Importi ricevuti|Importe recibido|Получено по планам|योजना अनुसार प्राप्त|Beérkezett összeg|Otrzymano zgodnie z planem|Ontvangen volgens plan|Planmäßig erhalten
Paid against these plans|计划已付款|Montants payés|Importi pagati|Importe pagado|Оплачено по планам|योजना अनुसार भुगतान|Kifizetett összeg|Zapłacono zgodnie z planem|Betaald volgens plan|Planmäßig bezahlt
No activity in this period.|此期间无交易。|Aucune activité.|Nessuna attività.|Sin actividad.|Нет операций.|कोई गतिविधि नहीं।|Nincs forgalom.|Brak operacji.|Geen activiteit.|Keine Buchungen.
No schedules yet.|暂无计划。|Aucun échéancier.|Nessuna scadenza.|Sin planes.|Нет планов.|कोई योजना नहीं।|Nincs ütemezés.|Brak planów.|Geen schema’s.|Keine Zeitpläne.
No backups yet.|暂无备份。|Aucune sauvegarde.|Nessun backup.|Sin copias.|Нет копий.|कोई बैकअप नहीं।|Nincs mentés.|Brak kopii.|Geen back-ups.|Keine Sicherungen.
No accounts.|暂无账户。|Aucun compte.|Nessun conto.|Sin cuentas.|Нет счетов.|कोई खाता नहीं।|Nincs számla.|Brak kont.|Geen rekeningen.|Keine Konten.
No payments due. Add a plan to track upcoming payments.|暂无到期款项。添加计划即可跟踪付款。|Aucune échéance. Ajoutez un plan.|Nessun pagamento dovuto. Aggiungi un piano.|No hay pagos pendientes. Añade un plan.|Нет платежей. Добавьте план.|कोई भुगतान देय नहीं। योजना जोड़ें।|Nincs esedékes fizetés. Adjon hozzá tervet.|Brak należności. Dodaj plan.|Geen betalingen. Voeg een plan toe.|Keine Zahlungen fällig. Plan hinzufügen.
All currencies|所有货币|Toutes les devises|Tutte le valute|Todas las monedas|Все валюты|सभी मुद्राएँ|Összes pénznem|Wszystkie waluty|Alle valuta’s|Alle Währungen
Saved %|储蓄率|Épargne %|Risparmio %|Ahorro %|Сбережения %|बचत %|Megtakarítás %|Oszczędności %|Gespaard %|Sparquote %
Actual net amount|实际净额|Montant net réel|Netto effettivo|Neto real|Фактическая сумма|वास्तविक शुद्ध राशि|Tényleges nettó összeg|Rzeczywista kwota netto|Werkelijk nettobedrag|Tatsächlicher Nettobetrag
Posting date|入账日期|Date comptable|Data di registrazione|Fecha contable|Дата проводки|लेनदेन तिथि|Könyvelés dátuma|Data księgowania|Boekingsdatum|Buchungsdatum
Last included date|结束日期（含）|Dernier jour inclus|Ultimo giorno incluso|Última fecha incluida|Последний день|अंतिम तिथि|Utolsó nap|Ostatni dzień|Laatste dag|Letzter Tag
Remove existing receipt|移除现有收据|Retirer le reçu|Rimuovi ricevuta|Quitar recibo|Удалить чек|रसीद हटाएँ|Bizonylat törlése|Usuń paragon|Bon verwijderen|Beleg entfernen
Only complete calendar periods count, including those with no transactions.|仅计算完整的日历周期，包括无交易的周期。|Seules les périodes complètes comptent, même sans transaction.|Solo periodi completi, anche senza transazioni.|Solo períodos completos, incluso sin movimientos.|Учитываются полные периоды, в том числе без операций.|बिना लेनदेन वाली पूरी अवधियाँ भी शामिल हैं।|Csak teljes időszakok, a forgalom nélküliek is.|Tylko pełne okresy, także bez transakcji.|Alleen volledige perioden, ook zonder transacties.|Nur volle Zeiträume, auch ohne Buchungen.
Choose what appears on this browser. Keep at least one widget visible.|为此浏览器选择至少一个组件。|Gardez au moins un widget visible.|Mantieni visibile almeno un widget.|Mantén al menos un widget visible.|Оставьте хотя бы один виджет.|कम से कम एक विजेट रखें।|Legalább egy elem maradjon látható.|Pozostaw przynajmniej jeden widżet.|Houd minstens één widget zichtbaar.|Mindestens ein Element muss sichtbar bleiben.
Transfer or adjust the current balance to zero before deleting.|删除前请将当前余额转出或调整为零。|Ramenez le solde à zéro avant suppression.|Azzera il saldo prima di eliminare.|Deja el saldo a cero antes de eliminar.|Перед удалением обнулите баланс.|हटाने से पहले शेष शून्य करें।|Törlés előtt nullázza az egyenleget.|Przed usunięciem wyzeruj saldo.|Zet het saldo eerst op nul.|Vor dem Löschen den Saldo auf null bringen.
End open plans in Income or Expenses before deleting.|删除前请先结束收支计划。|Terminez les plans avant suppression.|Chiudi i piani prima di eliminare.|Finaliza los planes antes de eliminar.|Сначала завершите планы.|हटाने से पहले योजनाएँ समाप्त करें।|Előbb zárja le a terveket.|Najpierw zakończ plany.|Beëindig eerst open plannen.|Zuerst offene Pläne beenden.`.split('\n').map(line=>{
 const cells=line.split('|');
 return [cells[0],cells];
}));
const aliases={
 'No posted activity.':'No activity in this period.', 'No spending recorded.':'No activity in this period.',
 Spending:'Expenses',expense:'Expenses',income:'Income',transfer:'Transfer',exchange:'Currency exchange',
 Exchange:'Currency exchange',opening:'Account opening',adjustment:'Balance adjustment',Adjustment:'Balance adjustment',
 'Balance Adjustment':'Balance adjustment',Remove:'Delete',delete:'Delete',restore:'Restore',
 'Use light mode':'Light mode','Use dark mode':'Dark mode','Restore backup':'Restore',
 Opening:'Opening balance',Closing:'Closing balance',Adjustments:'Balance adjustment'
};
const languagePicker=document.getElementById('language');
nativeNames.forEach((name,i)=>languagePicker.add(new Option(name,languageCodes[i])));
languagePicker.value=languageCodes.includes(localStorage.language)?localStorage.language:'en';
function tr(key){
 if(languagePicker.value==='en') return key;
 const row=translations.get(Object.hasOwn(aliases,key)?aliases[key]:key);
 return row?.[languagePicker.selectedIndex]||key;
}
const originals=new WeakMap();
function translateLabels(root=document){
 document.documentElement.lang=languagePicker.value;
 languagePicker.setAttribute('aria-label',tr('Language'));
 // Translate only label nodes, never transaction descriptions, account/category names or input data.
 const labels='#extra p,nav span,footer span,h1,main h2,button:not(aside button),label,th,.metric,.stats>div,.label,.amountLabel,.movementCard .note,#mode,#period option,#order option,select[name=kind] option,select[name=frequency] option,select[name=category] option[value=""],select[name=parent] option[value=""],#fields select[name=field] option';
 for(const el of root.querySelectorAll(labels)){
   if(el.tagName==='OPTION'&&!el.hasAttribute('value')) el.value=el.textContent;
   for(const node of el.childNodes){
     if(node.nodeType!==Node.TEXT_NODE) continue;
     const last=originals.get(node);
     const source=last?.translated===node.data?last.source:node.data;
     const key=source.split(' · ')[0].trim();
     const translated=key?source.replace(key,()=>tr(key)):source;
     if(node.data!==translated) node.data=translated;
     originals.set(node,{source,translated});
   }
 }
 for(const button of document.querySelectorAll('aside button')){
   button.title=button.querySelector('span').textContent;
   button.setAttribute('aria-label',button.title);
 }
 const search=root.querySelector('#query');
 if(search){
   search.placeholder=tr('Search');
   search.setAttribute('aria-label',tr('Search'));
 }
}
languagePicker.onchange=()=>{
 localStorage.language=languagePicker.value;
 if(state) currencyMenu();
 render();
};
